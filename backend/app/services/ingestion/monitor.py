import os
import asyncio
import logging
from typing import Dict
from datetime import datetime, timezone
from app.core.config import settings
from app.db.session import SessionLocal
from app.services.ingestion.suricata import SuricataLogParser
from app.services.ingestion.zeek import ZeekLogParser
from app.services.ingestion.live_sniffer import LivePacketSniffer
from app.services.detection.correlation import AlertCorrelationEngine
from app.services.demo.generator import DemoEventGenerator
from app.api.websocket import ws_manager
from app.services.ingestion.ip_info import get_org_short

logger = logging.getLogger("netsentinel.monitor")


class IngestionMonitorService:
    def __init__(self):
        self.running = False
        self.file_offsets: Dict[str, int] = {}
        self.recent_errors: list = []  # Last 20 ingestion errors for UI display

    async def start(self):
        self.running = True
        logger.info(f"Starting NetSentinel Ingestion Service in '{settings.NETSENTINEL_MODE}' mode.")
        
        # Seed initial demo events only if in demo mode
        if settings.NETSENTINEL_MODE == "demo":
            db = SessionLocal()
            try:
                DemoEventGenerator.seed_initial_demo_data(db, count=25)
            except Exception as e:
                logger.error(f"Error seeding demo data: {str(e)}")
            finally:
                db.close()

        # Start background loop
        asyncio.create_task(self._run_loop())

    async def stop(self):
        self.running = False
        logger.info("Ingestion service stopped.")

    async def _run_loop(self):
        while self.running:
            try:
                if settings.NETSENTINEL_MODE == "demo":
                    await self._step_demo_event()
                    await asyncio.sleep(4)
                elif settings.NETSENTINEL_MODE == "live":
                    # Check for file updates first
                    lines_read = await self._step_file_tailing()
                    if lines_read == 0:
                        # Direct Live Packet Capture on the active network interface
                        await self._step_live_sniff()
                    else:
                        await asyncio.sleep(1)
                else: # offline mode
                    await self._step_file_tailing()
                    await asyncio.sleep(2)
            except Exception as e:
                err_msg = f"{datetime.now(timezone.utc).strftime('%H:%M:%S')} — {str(e)}"
                logger.error(f"Error in ingestion monitor loop: {str(e)}")
                self.recent_errors.append(err_msg)
                self.recent_errors = self.recent_errors[-20:]  # Keep last 20
                await asyncio.sleep(3)

    async def _step_live_sniff(self):
        try:
            from app.services.ingestion.live_sniffer import LivePacketSniffer
            if not LivePacketSniffer.is_available():
                logger.warning("Scapy not installed — live packet capture unavailable. Install scapy for live mode.")
                await asyncio.sleep(5)
                return
            from scapy.all import sniff
            loop = asyncio.get_running_loop()
            # Capture up to 20 packets with 2 second timeout — real network monitoring
            pkts = await loop.run_in_executor(None, lambda: sniff(count=20, timeout=2, filter="ip or udp port 53"))
            if not pkts:
                await asyncio.sleep(1)
                return

            db = SessionLocal()
            processed = 0
            try:
                for pkt in pkts:
                    event_data = LivePacketSniffer.packet_to_event(pkt)
                    if event_data:
                        db_event, db_alert = AlertCorrelationEngine.process_event(db, event_data)
                        processed += 1
                        payload = {
                            "type": "new_event",
                            "event": {
                                "event_id": db_event.event_id,
                                "timestamp": db_event.timestamp.isoformat(),
                                "sensor": "live_interface",
                                "src_ip": db_event.src_ip,
                                "src_port": db_event.src_port,
                                "src_org": get_org_short(str(db_event.src_ip or "")),
                                "dest_ip": db_event.dest_ip,
                                "dest_port": db_event.dest_port,
                                "dest_org": get_org_short(str(db_event.dest_ip or "")),
                                "protocol": db_event.protocol,
                                "service": db_event.service,
                                "severity": db_event.severity,
                                "is_suspicious": db_event.is_suspicious,
                                "ml_predicted_label": db_event.ml_predicted_label,
                                "ml_confidence": db_event.ml_confidence,
                                "signature_name": db_event.signature_name,
                                "src_bytes": db_event.src_bytes,
                                "dest_bytes": db_event.dest_bytes,
                                "duration": db_event.duration,
                            }
                        }
                        if db_alert:
                            payload["alert"] = {
                                "alert_id": db_alert.alert_id,
                                "title": db_alert.title,
                                "severity": db_alert.severity,
                                "category": db_alert.category,
                                "src_ip": db_alert.src_ip,
                                "dest_ip": db_alert.dest_ip,
                                "created_at": db_alert.created_at.isoformat()
                            }
                        await ws_manager.broadcast(payload)
                if processed > 0:
                    logger.debug(f"Live capture: {processed} packets processed.")
            finally:
                db.close()
        except PermissionError:
            logger.error("Permission denied for packet capture. Please run backend as Administrator.")
            self.recent_errors.append("Packet capture requires Administrator privileges. Run PowerShell as Admin.")
            await asyncio.sleep(10)
        except Exception as err:
            logger.warning(f"Live sniffing iteration warning: {err}")
            self.recent_errors.append(f"Live sniff error: {str(err)}")
            self.recent_errors = self.recent_errors[-20:]
            await asyncio.sleep(2)

    async def _step_demo_event(self):
        db = SessionLocal()
        try:
            event_data = DemoEventGenerator.generate_event()
            db_event, db_alert = AlertCorrelationEngine.process_event(db, event_data)

            # Broadcast to UI via WebSocket
            payload = {
                "type": "new_event",
                "event": {
                    "event_id": db_event.event_id,
                    "timestamp": db_event.timestamp.isoformat(),
                    "sensor": db_event.sensor,
                    "src_ip": db_event.src_ip,
                    "src_port": db_event.src_port,
                    "src_org": get_org_short(str(db_event.src_ip or "")),
                    "dest_ip": db_event.dest_ip,
                    "dest_port": db_event.dest_port,
                    "dest_org": get_org_short(str(db_event.dest_ip or "")),
                    "protocol": db_event.protocol,
                    "service": db_event.service,
                    "severity": db_event.severity,
                    "is_suspicious": db_event.is_suspicious,
                    "ml_predicted_label": db_event.ml_predicted_label,
                    "ml_confidence": db_event.ml_confidence,
                    "signature_name": db_event.signature_name
                }
            }
            if db_alert:
                payload["alert"] = {
                    "alert_id": db_alert.alert_id,
                    "title": db_alert.title,
                    "severity": db_alert.severity,
                    "category": db_alert.category,
                    "src_ip": db_alert.src_ip,
                    "dest_ip": db_alert.dest_ip,
                    "created_at": db_alert.created_at.isoformat()
                }

            await ws_manager.broadcast(payload)
        finally:
            db.close()

    async def _step_file_tailing(self) -> int:
        total_read = 0
        # 1. Check Suricata EVE file
        if os.path.exists(settings.SURICATA_EVE_PATH):
            total_read += await self._tail_file(settings.SURICATA_EVE_PATH, SuricataLogParser.parse_line)

        # 2. Check Zeek conn.log file
        if os.path.exists(settings.ZEEK_CONN_PATH):
            total_read += await self._tail_file(settings.ZEEK_CONN_PATH, ZeekLogParser.parse_line)
        return total_read

    async def _tail_file(self, filepath: str, parser_func) -> int:
        offset = self.file_offsets.get(filepath, 0)
        file_size = os.path.getsize(filepath)

        # Check for log rotation (file shrank)
        if file_size < offset:
            offset = 0

        if file_size == offset:
            return 0

        db = SessionLocal()
        count = 0
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                f.seek(offset)
                lines = f.readlines()
                self.file_offsets[filepath] = f.tell()

            for line in lines:
                evt_data = parser_func(line)
                if evt_data:
                    count += 1
                    db_event, db_alert = AlertCorrelationEngine.process_event(db, evt_data)
                    payload = {
                        "type": "new_event",
                        "event": {
                            "event_id": db_event.event_id,
                            "timestamp": db_event.timestamp.isoformat(),
                            "sensor": db_event.sensor,
                            "src_ip": db_event.src_ip,
                            "src_port": db_event.src_port,
                            "dest_ip": db_event.dest_ip,
                            "dest_port": db_event.dest_port,
                            "protocol": db_event.protocol,
                            "service": db_event.service,
                            "severity": db_event.severity,
                            "is_suspicious": db_event.is_suspicious,
                            "signature_name": db_event.signature_name
                        }
                    }
                    if db_alert:
                        payload["alert"] = {
                            "alert_id": db_alert.alert_id,
                            "title": db_alert.title,
                            "severity": db_alert.severity,
                            "category": db_alert.category,
                            "src_ip": db_alert.src_ip,
                            "dest_ip": db_alert.dest_ip,
                            "created_at": db_alert.created_at.isoformat()
                        }
                    await ws_manager.broadcast(payload)
        except Exception as e:
            logger.error(f"Error tailing {filepath}: {str(e)}")
        finally:
            db.close()
        return count


ingestion_monitor = IngestionMonitorService()


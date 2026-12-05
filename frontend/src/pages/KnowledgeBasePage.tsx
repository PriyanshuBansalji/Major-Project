import React, { useState, useEffect } from 'react';
import {
  Database,
  Upload,
  Search,
  Trash2,
  FileText,
  CheckCircle2,
  RefreshCw,
  BookOpen,
  ArrowRight
} from 'lucide-react';
import { api } from '../lib/api';
import { KnowledgeDocument } from '../types';

export const KnowledgeBasePage: React.FC = () => {
  const [docs, setDocs] = useState<KnowledgeDocument[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploadTitle, setUploadTitle] = useState('');
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  // Search Test State
  const [searchQuery, setSearchQuery] = useState('EternalBlue port 445 SMB');
  const [searchLoading, setSearchLoading] = useState(false);
  const [searchResults, setSearchResults] = useState<any[]>([]);

  const fetchDocs = async () => {
    try {
      setLoading(true);
      const res = await api.getDocuments();
      setDocs(res);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile || !uploadTitle.trim()) return;
    setUploading(true);
    setUploadError(null);
    try {
      await api.uploadDocument(uploadFile, uploadTitle);
      setUploadTitle('');
      setUploadFile(null);
      fetchDocs();
    } catch (err: any) {
      setUploadError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      setDocs((prev) => prev.filter((d) => d.doc_id !== docId));
    } catch (err) {
      console.error(err);
    }
  };

  const handleTestSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    setSearchLoading(true);
    try {
      const res = await api.searchKnowledge(searchQuery, 4);
      setSearchResults(res.results || []);
    } catch (err) {
      console.error(err);
    } finally {
      setSearchLoading(false);
    }
  };

  return (
    <div className="flex-1 p-6 space-y-6 overflow-y-auto">
      {/* Banner */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Database className="w-5 h-5 text-cyan-400" />
            RAG Knowledge Base & Cybersecurity Threat Intelligence
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Upload security documents to help the AI give better answers about attacks and threats.
          </p>
        </div>
        <button
          onClick={fetchDocs}
          className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Form */}
        <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <Upload className="w-4 h-4 text-cyan-400" />
              Ingest Security Documentation
            </h3>
            <p className="text-xs text-slate-400">
              Upload PDF, TXT, or Markdown files. The AI will use them to answer security questions.
            </p>
          </div>

          <form onSubmit={handleUpload} className="space-y-3">
            <div>
              <label className="text-xs text-slate-300 font-medium block mb-1">Document Title</label>
              <input
                type="text"
                value={uploadTitle}
                onChange={(e) => setUploadTitle(e.target.value)}
                placeholder="e.g. Incident Response Playbook"
                className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:border-cyan-500"
              />
            </div>

            <div className="border border-dashed border-slate-700 hover:border-cyan-500 rounded-lg p-4 text-center cursor-pointer transition-colors bg-slate-950/40">
              <input
                type="file"
                accept=".txt,.md,.pdf"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                className="hidden"
                id="doc-file-input"
              />
              <label htmlFor="doc-file-input" className="cursor-pointer space-y-1 block">
                <FileText className="w-6 h-6 text-cyan-400 mx-auto" />
                <div className="text-xs text-slate-300 font-medium">
                  {uploadFile ? uploadFile.name : 'Select .txt, .md, or .pdf'}
                </div>
                <div className="text-[10px] text-slate-400">Max size 10MB</div>
              </label>
            </div>

            {uploadError && (
              <div className="p-2.5 rounded bg-red-950/60 border border-red-800 text-xs text-red-300">
                {uploadError}
              </div>
            )}

            <button
              type="submit"
              disabled={!uploadFile || !uploadTitle.trim() || uploading}
              className="w-full py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white font-medium text-xs flex items-center justify-center gap-2 transition-colors"
            >
              {uploading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Upload className="w-3.5 h-3.5" />}
              <span>Vectorize & Index Document</span>
            </button>
          </form>
        </div>

        {/* Document List Table (2 Cols) */}
        <div className="lg:col-span-2 p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-3 flex flex-col">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-cyan-400" />
              Indexed Documents Collection
            </h3>
            <span className="text-xs font-mono text-slate-400">{docs.length} documents indexed</span>
          </div>

          <div className="flex-1 overflow-y-auto max-h-72 border border-slate-800 rounded-lg">
            <table className="w-full text-left text-xs border-collapse">
              <thead className="bg-[#0b1324] sticky top-0 border-b border-slate-800 text-slate-400 uppercase text-[10px]">
                <tr>
                  <th className="p-2.5">Title</th>
                  <th className="p-2.5">File</th>
                  <th className="p-2.5">Type</th>
                  <th className="p-2.5">Chunks</th>
                  <th className="p-2.5">Status</th>
                  <th className="p-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 font-mono">
                {docs.map((doc) => (
                  <tr key={doc.doc_id} className="hover:bg-slate-800/40">
                    <td className="p-2.5 font-sans font-medium text-slate-200">{doc.title}</td>
                    <td className="p-2.5 text-slate-400 text-[11px]">{doc.filename}</td>
                    <td className="p-2.5 uppercase text-cyan-400 text-[10px]">{doc.file_type}</td>
                    <td className="p-2.5 text-slate-300">{doc.chunk_count}</td>
                    <td className="p-2.5">
                      <span className="px-1.5 py-0.5 rounded text-[10px] bg-emerald-950 text-emerald-400 border border-emerald-800 font-sans">
                        {doc.status}
                      </span>
                    </td>
                    <td className="p-2.5 text-right font-sans">
                      <button
                        onClick={() => handleDelete(doc.doc_id)}
                        className="p-1 rounded text-red-400 hover:bg-red-950/60 transition-colors"
                        title="Delete Document from Vector Index"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </td>
                  </tr>
                ))}
                {docs.length === 0 && (
                  <tr>
                    <td colSpan={6} className="text-center py-8 text-slate-400 font-sans">
                      No documents currently indexed. Upload one above.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Semantic Search Test Bench */}
      <div className="p-5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-4">
        <div>
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Search className="w-4 h-4 text-cyan-400" />
            Semantic Retrieval Test Bench
          </h3>
          <p className="text-xs text-slate-400">
            Query the vector database to inspect chunk rankings, similarity distances, and citation metadata.
          </p>
        </div>

        <form onSubmit={handleTestSearch} className="flex gap-2">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search cybersecurity guidance..."
            className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
          />
          <button
            type="submit"
            disabled={searchLoading}
            className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs flex items-center gap-1.5 transition-colors"
          >
            {searchLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Search className="w-3.5 h-3.5" />}
            <span>Retrieve Chunks</span>
          </button>
        </form>

        {/* Results */}
        {searchResults.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
            {searchResults.map((item, idx) => (
              <div key={idx} className="p-3.5 rounded-lg bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-cyan-300 font-sans">{item.title}</span>
                  <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono text-[10px]">
                    Relevance: {(item.score * 100).toFixed(1)}%
                  </span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed font-sans">{item.content}</p>
                <div className="text-[10px] text-slate-400 font-mono pt-1 border-t border-slate-800">
                  Chunk: {item.chunk_id}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};


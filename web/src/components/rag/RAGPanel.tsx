import React, { useState } from 'react';
import { Send, Sparkles, AlertCircle, FileText } from 'lucide-react';
import { queryRAG } from '../../api/client';


export const RAGPanel = () => {
    const [query, setQuery] = useState('');
    const [loading, setLoading] = useState(false);
    const [response, setResponse] = useState<any>(null);

    const handleSearch = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!query.trim()) return;

        setLoading(true);
        try {
            const res = await queryRAG(query);
            setResponse(res);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex flex-col h-full bg-white border-l border-gray-200">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between bg-gray-50">
                <h3 className="font-semibold text-gray-800 flex items-center gap-2">
                    <Sparkles size={18} className="text-accent" />
                    Clinical Assistant
                </h3>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {response ? (
                    <div className="space-y-6">
                        <div className="prose prose-sm">
                            <p className="text-gray-800 leading-relaxed">{response.answer}</p>
                        </div>

                        {response.findings && response.findings.length > 0 && (
                            <div className="bg-blue-50 p-3 rounded-lg border border-blue-100">
                                <h4 className="text-xs font-bold text-blue-800 uppercase mb-2">Key Findings</h4>
                                <ul className="list-disc list-inside text-sm text-blue-900 space-y-1">
                                    {response.findings.map((f: string, i: number) => (
                                        <li key={i}>{f}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {response.citations && response.citations.length > 0 && (
                            <div>
                                <h4 className="text-xs font-bold text-gray-500 uppercase mb-2">Evidence</h4>
                                <div className="space-y-2">
                                    {response.citations.map((cit: any, i: number) => (
                                        <div key={i} className="text-xs bg-gray-50 p-2 rounded border border-gray-100 hover:bg-gray-100 cursor-pointer transition-colors">
                                            <div className="font-medium text-gray-700 flex items-center gap-1">
                                                <FileText size={12} />
                                                {cit.file_name} <span className="text-gray-400">p.{cit.page_number}</span>
                                            </div>
                                            <p className="text-gray-500 mt-1 line-clamp-2">{cit.text_preview}</p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        <div className="flex items-center gap-2 text-xs text-gray-400 mt-4 border-t pt-2">
                            <span>Confidence: {(response.confidence_score * 100).toFixed(0)}%</span>
                            {response.confidence_score < 0.7 && (
                                <span className="flex items-center gap-1 text-amber-600"><AlertCircle size={12} /> Low Confidence</span>
                            )}
                        </div>
                    </div>
                ) : (
                    <div className="h-full flex flex-col items-center justify-center text-gray-400 text-center p-8">
                        <Sparkles size={48} className="mb-4 text-gray-200" />
                        <p className="text-sm">Ask a clinical question to retrieve insights from patient records.</p>
                    </div>
                )}
            </div>

            <div className="p-4 border-t border-gray-100 bg-gray-50">
                <form onSubmit={handleSearch} className="relative">
                    <input
                        type="text"
                        value={query}
                        onChange={(e) => setQuery(e.target.value)}
                        placeholder="Ask about findings, history..."
                        className="w-full pl-4 pr-10 py-3 rounded-lg border border-gray-200 focus:outline-none focus:ring-2 focus:ring-accent/50 focus:border-accent text-sm shadow-sm"
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        disabled={loading}
                        className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-gray-400 hover:text-accent disabled:opacity-50"
                    >
                        <Send size={18} />
                    </button>
                </form>
            </div>
        </div>
    );
};

import { useState } from 'react';
import { RAGPanel } from '../components/rag/RAGPanel';
import { ChevronLeft, ZoomIn, ZoomOut, Maximize } from 'lucide-react';
import { Link, useParams } from 'react-router-dom';
import { getDocumentUrl } from '../api/client';

export const DocumentViewer = () => {
    const { id } = useParams<{ id: string }>();
    const [ragOpen] = useState(true);
    const documentUrl = id ? getDocumentUrl(id) : '';

    return (
        <div className="flex h-[calc(100vh-4rem)] -m-8">
            {/* Viewer Area */}
            <div className="flex-1 flex flex-col bg-gray-100 relative">
                {/* Toolbar */}
                <div className="h-12 bg-white border-b border-gray-200 flex items-center justify-between px-4">
                    <div className="flex items-center gap-4">
                        <Link to="/documents" className="p-1 hover:bg-gray-100 rounded text-gray-500">
                            <ChevronLeft size={20} />
                        </Link>
                        <span className="font-medium text-gray-700">{id}</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <button className="p-1.5 hover:bg-gray-100 rounded text-gray-500"><ZoomOut size={18} /></button>
                        <span className="text-xs text-gray-500 font-mono">100%</span>
                        <button className="p-1.5 hover:bg-gray-100 rounded text-gray-500"><ZoomIn size={18} /></button>
                        <div className="w-px h-4 bg-gray-300 mx-2" />
                        <button className="p-1.5 hover:bg-gray-100 rounded text-gray-500"><Maximize size={18} /></button>
                    </div>
                </div>

                {/* PDF Canvas */}
                <div className="flex-1 overflow-auto p-8 flex justify-center">
                    <div className="w-full h-full bg-white shadow-lg relative">
                        {documentUrl ? (
                            <iframe
                                src={documentUrl}
                                className="w-full h-full border-none"
                                title="Document Viewer"
                            />
                        ) : (
                            <div className="flex items-center justify-center h-full text-gray-500">
                                Document not found
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* RAG Panel */}
            {ragOpen && (
                <div className="w-96 relative z-10">
                    <RAGPanel />
                </div>
            )}
        </div>
    );
};

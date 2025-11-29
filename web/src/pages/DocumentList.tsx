import React, { useState, useEffect } from 'react';
import { FileText, Upload, Filter, Search, MoreVertical } from 'lucide-react';
import { uploadDocument, getDocuments } from '../api/client';
import { useNavigate } from 'react-router-dom';

export const DocumentList = () => {
    const navigate = useNavigate();
    const [uploading, setUploading] = useState(false);
    const [documents, setDocuments] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    const fetchDocuments = async () => {
        try {
            const docs = await getDocuments();
            setDocuments(docs);
        } catch (err) {
            console.error("Failed to fetch documents", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchDocuments();
    }, []);

    const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setUploading(true);
            try {
                await uploadDocument(e.target.files[0]);
                await fetchDocuments(); // Refresh list
            } catch (err) {
                console.error(err);
            } finally {
                setUploading(false);
            }
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">Documents</h1>
                    <p className="text-gray-500">Manage and view patient medical records</p>
                </div>
                <div className="flex items-center gap-3">
                    <label className={`flex items-center gap-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-primary/90 cursor-pointer transition-colors ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}>
                        <Upload size={18} />
                        <span>{uploading ? 'Uploading...' : 'Upload Document'}</span>
                        <input type="file" className="hidden" onChange={handleUpload} accept=".pdf,.txt,.docx" disabled={uploading} />
                    </label>
                </div>
            </div>

            {/* Filters */}
            <div className="flex items-center gap-4 bg-white p-4 rounded-lg border border-gray-200 shadow-sm">
                <div className="flex-1 relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
                    <input
                        type="text"
                        placeholder="Search documents..."
                        className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-md focus:outline-none focus:ring-2 focus:ring-accent/50"
                    />
                </div>
                <button className="flex items-center gap-2 px-3 py-2 border border-gray-200 rounded-md text-gray-600 hover:bg-gray-50">
                    <Filter size={18} />
                    <span>Filter</span>
                </button>
            </div>

            {/* List */}
            <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
                <table className="w-full text-left text-sm">
                    <thead className="bg-gray-50 border-b border-gray-200">
                        <tr>
                            <th className="px-6 py-3 font-medium text-gray-500">Name</th>
                            <th className="px-6 py-3 font-medium text-gray-500">Type</th>
                            <th className="px-6 py-3 font-medium text-gray-500">Patient</th>
                            <th className="px-6 py-3 font-medium text-gray-500">Date</th>
                            <th className="px-6 py-3 font-medium text-gray-500">Actions</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                        {loading ? (
                            <tr>
                                <td colSpan={5} className="px-6 py-8 text-center text-gray-500">Loading documents...</td>
                            </tr>
                        ) : documents.length === 0 ? (
                            <tr>
                                <td colSpan={5} className="px-6 py-8 text-center text-gray-500">No documents found. Upload one to get started.</td>
                            </tr>
                        ) : (
                            documents.map((doc) => (
                                <tr key={doc.id} className="hover:bg-gray-50 group cursor-pointer" onClick={() => navigate(`/documents/${doc.id}`)}>
                                    <td className="px-6 py-4">
                                        <div className="flex items-center gap-3">
                                            <div className="p-2 bg-blue-50 text-blue-600 rounded">
                                                <FileText size={18} />
                                            </div>
                                            <span className="font-medium text-gray-900">{doc.name}</span>
                                        </div>
                                    </td>
                                    <td className="px-6 py-4 text-gray-600">{doc.type}</td>
                                    <td className="px-6 py-4 text-gray-600">{doc.patient}</td>
                                    <td className="px-6 py-4 text-gray-600">{doc.date}</td>
                                    <td className="px-6 py-4">
                                        <button className="p-1 hover:bg-gray-200 rounded text-gray-400 hover:text-gray-600">
                                            <MoreVertical size={16} />
                                        </button>
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
};

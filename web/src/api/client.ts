import axios from 'axios';

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add auth interceptor for dev
api.interceptors.request.use((config) => {
    const token = "valid-token"; // Mock token for dev
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export const uploadDocument = async (file: File, patientId?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (patientId) {
        formData.append('patient_id', patientId);
    }
    const response = await api.post('/ingest/upload', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const getDocuments = async () => {
    const response = await api.get('/ingest/list');
    return response.data;
};

export const getDocumentUrl = (filename: string) => {
    return `${api.defaults.baseURL}/ingest/files/${filename}`;
};

export const queryRAG = async (query: string, patientId?: string, filters?: any) => {
    const response = await api.post('/rag/query', {
        query,
        patient_id: patientId,
        filters,
    });
    return response.data;
};

export default api;

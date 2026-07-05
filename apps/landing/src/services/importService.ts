import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api/tenant/integrations`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Data Import API
export const importService = {
  // File Upload
  uploadFile: async (file: File, importType: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('import_type', importType);

    const response = await apiClient.post('/imports/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get Import Session
  getImportSession: async (importId: string) => {
    const response = await apiClient.get(`/imports/${importId}/`);
    return response.data;
  },

  // Parse File
  parseFile: async (importId: string) => {
    const response = await apiClient.post(`/imports/${importId}/parse/`);
    return response.data;
  },

  // Validate Data
  validateData: async (importId: string) => {
    const response = await apiClient.post(`/imports/${importId}/validate/`);
    return response.data;
  },

  // Normalize Data
  normalizeData: async (importId: string) => {
    const response = await apiClient.post(`/imports/${importId}/normalize/`);
    return response.data;
  },

  // Get Preview
  getPreview: async (importId: string) => {
    const response = await apiClient.get(`/imports/${importId}/preview/`);
    return response.data;
  },

  // Get Staging Records
  getStagingRecords: async (importId: string, params?: any) => {
    const response = await apiClient.get(`/imports/${importId}/staging-records/`, { params });
    return response.data;
  },

  // List Import Sessions
  listImports: async (params?: any) => {
    const response = await apiClient.get('/imports/', { params });
    return response.data;
  },

  // Delete Import Session
  deleteImport: async (importId: string) => {
    const response = await apiClient.delete(`/imports/${importId}/`);
    return response.data;
  },
};

// Connector API
export const connectorService = {
  // List Connectors
  listConnectors: async () => {
    const response = await apiClient.get('/connectors/');
    return response.data;
  },

  // Create Connector
  createConnector: async (connectorData: any) => {
    const response = await apiClient.post('/connectors/', connectorData);
    return response.data;
  },

  // Get Connector
  getConnector: async (connectorId: string) => {
    const response = await apiClient.get(`/connectors/${connectorId}/`);
    return response.data;
  },

  // Update Connector
  updateConnector: async (connectorId: string, connectorData: any) => {
    const response = await apiClient.put(`/connectors/${connectorId}/`, connectorData);
    return response.data;
  },

  // Delete Connector
  deleteConnector: async (connectorId: string) => {
    const response = await apiClient.delete(`/connectors/${connectorId}/`);
    return response.data;
  },

  // Test Connection
  testConnection: async (connectorId: string) => {
    const response = await apiClient.post(`/connectors/${connectorId}/test/`);
    return response.data;
  },

  // Sync Data
  syncData: async (connectorId: string) => {
    const response = await apiClient.post(`/connectors/${connectorId}/sync/`);
    return response.data;
  },

  // API Sync
  apiSync: async (connectorId: string) => {
    const response = await apiClient.post(`/api-sync/${connectorId}/`);
    return response.data;
  },
};

// OAuth API
export const oauthService = {
  // QuickBooks OAuth
  quickbooks: {
    getAuthUrl: async (connectorId: string) => {
      const response = await apiClient.get(`/oauth/quickbooks/?connector_id=${connectorId}`);
      return response.data;
    },
    handleCallback: async (code: string, connectorId: string) => {
      const response = await apiClient.post('/oauth/quickbooks/', {
        code,
        connector_id: connectorId,
      });
      return response.data;
    },
  },

  // Xero OAuth
  xero: {
    getAuthUrl: async (connectorId: string) => {
      const response = await apiClient.get(`/oauth/xero/?connector_id=${connectorId}`);
      return response.data;
    },
    handleCallback: async (code: string, connectorId: string) => {
      const response = await apiClient.post('/oauth/xero/', {
        code,
        connector_id: connectorId,
      });
      return response.data;
    },
  },

  // MYOB OAuth
  myob: {
    getAuthUrl: async (connectorId: string) => {
      const response = await apiClient.get(`/oauth/myob/?connector_id=${connectorId}`);
      return response.data;
    },
    handleCallback: async (code: string, connectorId: string) => {
      const response = await apiClient.post('/oauth/myob/', {
        code,
        connector_id: connectorId,
      });
      return response.data;
    },
  },
};

// Authentication API
export const authService = {
  // SAP Authentication
  sap: async (authData: any) => {
    const response = await apiClient.post('/auth/sap/', authData);
    return response.data;
  },

  // NetSuite Authentication
  netsuite: async (authData: any) => {
    const response = await apiClient.post('/auth/netsuite/', authData);
    return response.data;
  },
};

// OAuth Token API
export const tokenService = {
  // List OAuth Tokens
  listTokens: async () => {
    const response = await apiClient.get('/oauth-tokens/');
    return response.data;
  },

  // Create OAuth Token
  createToken: async (tokenData: any) => {
    const response = await apiClient.post('/oauth-tokens/', tokenData);
    return response.data;
  },

  // Refresh Token
  refreshToken: async (tokenId: string) => {
    const response = await apiClient.post(`/oauth-tokens/${tokenId}/refresh/`);
    return response.data;
  },

  // Delete Token
  deleteToken: async (tokenId: string) => {
    const response = await apiClient.delete(`/oauth-tokens/${tokenId}/`);
    return response.data;
  },
};

// API Credentials API
export const credentialService = {
  // List Credentials
  listCredentials: async () => {
    const response = await apiClient.get('/api-credentials/');
    return response.data;
  },

  // Create Credential
  createCredential: async (credentialData: any) => {
    const response = await apiClient.post('/api-credentials/', credentialData);
    return response.data;
  },

  // Update Credential
  updateCredential: async (credentialId: string, credentialData: any) => {
    const response = await apiClient.put(`/api-credentials/${credentialId}/`, credentialData);
    return response.data;
  },

  // Delete Credential
  deleteCredential: async (credentialId: string) => {
    const response = await apiClient.delete(`/api-credentials/${credentialId}/`);
    return response.data;
  },
};

// Data Sync API
export const syncService = {
  // List Sync Sessions
  listSyncs: async () => {
    const response = await apiClient.get('/data-syncs/');
    return response.data;
  },

  // Create Sync Session
  createSync: async (syncData: any) => {
    const response = await apiClient.post('/data-syncs/', syncData);
    return response.data;
  },

  // Get Sync Session
  getSync: async (syncId: string) => {
    const response = await apiClient.get(`/data-syncs/${syncId}/`);
    return response.data;
  },

  // Get Sync Status
  getSyncStatus: async (syncId: string) => {
    const response = await apiClient.get(`/data-syncs/${syncId}/status/`);
    return response.data;
  },
};

// Statistics API
export const statsService = {
  // Get Import Statistics
  getImportStats: async () => {
    const response = await apiClient.get('/stats/imports/');
    return response.data;
  },

  // Get Connector Statistics
  getConnectorStats: async () => {
    const response = await apiClient.get('/stats/connectors/');
    return response.data;
  },

  // Get Sync Statistics
  getSyncStats: async () => {
    const response = await apiClient.get('/stats/syncs/');
    return response.data;
  },
};

// Error handling utility
export const handleApiError = (error: any) => {
  if (error.response) {
    // Server responded with error status
    const message = error.response.data?.message || error.response.data?.error || 'An error occurred';
    return {
      message,
      status: error.response.status,
      data: error.response.data,
    };
  } else if (error.request) {
    // Request was made but no response received
    return {
      message: 'Network error - please check your connection',
      status: 0,
      data: null,
    };
  } else {
    // Something else happened
    return {
      message: error.message || 'An unexpected error occurred',
      status: 0,
      data: null,
    };
  }
};

// File upload utility
export const uploadFile = async (file: File, onProgress?: (progress: number) => void) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post('/imports/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onProgress && progressEvent.total) {
        const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        onProgress(progress);
      }
    },
  });

  return response.data;
};

// Batch operations
export const batchService = {
  // Batch validate records
  batchValidate: async (recordIds: string[]) => {
    const response = await apiClient.post('/batch/validate/', { record_ids: recordIds });
    return response.data;
  },

  // Batch normalize records
  batchNormalize: async (recordIds: string[]) => {
    const response = await apiClient.post('/batch/normalize/', { record_ids: recordIds });
    return response.data;
  },

  // Batch import records
  batchImport: async (recordIds: string[]) => {
    const response = await apiClient.post('/batch/import/', { record_ids: recordIds });
    return response.data;
  },
};

export default {
  importService,
  connectorService,
  oauthService,
  authService,
  tokenService,
  credentialService,
  syncService,
  statsService,
  batchService,
  handleApiError,
  uploadFile,
};

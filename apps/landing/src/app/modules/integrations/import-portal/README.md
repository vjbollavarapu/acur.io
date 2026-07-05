# Data Import Portal

A comprehensive data import portal for the Acurio platform that supports multiple import methods with AI-powered validation and processing.

## Features

### 🚀 **Multi-Method Import Support**
- **API Connections**: Real-time sync with accounting/ERP systems
- **File Upload**: CSV, Excel, and PDF file processing
- **AI-Powered Processing**: Intelligent data extraction and validation

### 📊 **API Connections**
- **QuickBooks Online**: OAuth2 integration
- **Xero**: OAuth2 integration
- **MYOB**: OAuth2 integration
- **SAP**: Multiple authentication methods (Basic, OAuth2, API Key)
- **Oracle NetSuite**: Token-Based Authentication

### 📁 **File Import**
- **CSV Files**: Structured data import with validation
- **Excel Files**: .xlsx and .xls support with multiple sheets
- **PDF Files**: AI-powered table extraction and OCR processing

### 🔍 **Data Validation**
- **Real-time Validation**: Instant error detection and reporting
- **Duplicate Detection**: Smart duplicate identification
- **Data Quality Scoring**: Confidence metrics for all extractions
- **Interactive Review**: Fix issues before final import

## Components

### Main Portal (`page.tsx`)
The main import portal component with tabbed interface:
- Statistics dashboard
- Tab navigation
- Recent imports tracking
- Import session management

### API Connections Tab (`ApiConnectionsTab.tsx`)
- Connector listing with status indicators
- OAuth2 flow management
- Connection testing and health monitoring
- Real-time sync capabilities

### File Upload Tab (`FileUploadTab.tsx`)
- Drag & drop file upload
- Progress tracking
- Data preview
- Format validation

### PDF Upload Tab (`PdfUploadTab.tsx`)
- AI-powered PDF processing
- Table extraction with confidence scoring
- OCR for scanned documents
- Processing metadata and warnings

### Data Validation Tab (`DataValidationTab.tsx`)
- Comprehensive validation results
- Issue categorization (errors, warnings, info)
- Interactive issue resolution
- Batch operations support

## API Integration

### Import Service (`importService.ts`)
Complete API service layer with methods for:
- File upload and processing
- Import session management
- Data validation and normalization
- Staging record management

### OAuth Services
- QuickBooks, Xero, MYOB OAuth2 flows
- Token management and refresh
- Authentication state handling

### Connector Services
- CRUD operations for connectors
- Connection testing
- Data synchronization
- Health monitoring

## Usage

### 1. API Connection Setup
```typescript
// Connect to QuickBooks
const authUrl = await oauthService.quickbooks.getAuthUrl(connectorId);
// Handle OAuth callback
const result = await oauthService.quickbooks.handleCallback(code, connectorId);
```

### 2. File Upload
```typescript
// Upload CSV file
const importSession = await importService.uploadFile(file, 'csv');
// Parse and validate
await importService.parseFile(importSession.id);
await importService.validateData(importSession.id);
```

### 3. Data Validation
```typescript
// Get validation results
const validation = await importService.getStagingRecords(importId);
// Batch operations
await batchService.batchValidate(recordIds);
```

## File Format Requirements

### CSV Files
- First row: column headers
- Required columns: Date, Account, Description, Debit, Credit
- Date format: YYYY-MM-DD or MM/DD/YYYY
- Numeric amounts (no currency symbols)

### Excel Files
- Data in first worksheet
- Same column requirements as CSV
- Supports .xlsx and .xls formats
- Maximum size: 10MB

### PDF Files
- Structured tables (best results)
- Scanned documents (OCR processing)
- Bank statements and invoices
- Maximum size: 20MB

## AI Processing Features

### PDF Extraction
- **Table Detection**: Automatic table identification
- **OCR Processing**: Text extraction from scanned documents
- **Confidence Scoring**: Quality metrics for each extracted value
- **Smart Recognition**: Date and amount format detection
- **Duplicate Detection**: Identifies potential duplicates

### Data Validation
- **Format Validation**: Date, numeric, and text format checks
- **Business Rules**: Custom validation rules
- **Cross-Reference**: Account code validation
- **Completeness**: Required field validation

## Security Features

### Data Protection
- **Tenant Isolation**: All data isolated by tenant
- **Encrypted Storage**: Secure credential and token storage
- **Audit Logging**: Complete activity tracking
- **Access Control**: Role-based permissions

### API Security
- **OAuth2 Flows**: Secure authentication
- **Token Management**: Automatic refresh and expiration
- **Rate Limiting**: API call throttling
- **Input Validation**: Comprehensive data validation

## Performance Optimizations

### File Processing
- **Chunked Processing**: Large file handling
- **Background Tasks**: Non-blocking operations
- **Progress Tracking**: Real-time status updates
- **Memory Management**: Efficient resource usage

### API Integration
- **Connection Pooling**: Optimized API calls
- **Caching**: Response caching strategies
- **Retry Logic**: Automatic retry with backoff
- **Batch Operations**: Bulk data processing

## Error Handling

### User-Friendly Messages
- Clear error descriptions
- Actionable suggestions
- Context-aware help
- Recovery options

### Technical Error Management
- Comprehensive logging
- Error categorization
- Retry mechanisms
- Fallback strategies

## Monitoring and Analytics

### Import Statistics
- Success/failure rates
- Processing times
- Data quality metrics
- User activity tracking

### Performance Metrics
- API response times
- File processing speeds
- Error rates
- Resource utilization

## Future Enhancements

### Planned Features
- **Additional Connectors**: More ERP/accounting systems
- **Real-time Webhooks**: Live data synchronization
- **Advanced AI**: Machine learning for data matching
- **Automated Reconciliation**: Smart transaction matching
- **Custom Transformations**: User-defined data rules

### Integration Opportunities
- **Third-party Providers**: External data sources
- **Banking APIs**: Direct bank integration
- **Tax Systems**: Tax filing integration
- **Reporting Tools**: Advanced analytics integration

## Development

### Prerequisites
- Node.js 18+
- Next.js 14+
- TypeScript
- TailwindCSS
- shadcn/ui components

### Setup
```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Run tests
npm run test

# Build for production
npm run build
```

### Testing
- Unit tests for components
- Integration tests for API calls
- E2E tests for user workflows
- Performance testing

## Contributing

### Code Standards
- TypeScript strict mode
- ESLint configuration
- Prettier formatting
- Component documentation

### Pull Request Process
1. Create feature branch
2. Write tests
3. Update documentation
4. Submit PR with description
5. Code review and approval

## Support

### Documentation
- Component API documentation
- Usage examples
- Troubleshooting guides
- Video tutorials

### Community
- GitHub issues
- Discord community
- Stack Overflow
- Developer forums

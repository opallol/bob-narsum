# BOB-Narsum Architecture Summary

## System Overview

BOB-Narsum (Budget Operations Bot - Narrative Summary) adalah WhatsApp AI Agent yang dirancang khusus untuk analisis anggaran KPPN (Kantor Pelayanan Perbendaharaan Negara). Sistem ini mengintegrasikan WhatsApp Web automation, AI processing, dan Excel analysis untuk memberikan assistant yang responsif dan contextual.

## High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   WhatsApp      │    │   BOB-Narsum     │    │   DeepSeek AI   │
│   Web Client    │◄──►│   Core System    │◄──►│   API Service   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │   Excel Analysis │
                       │   & IKPA Engine  │
                       └──────────────────┘
```

## Core Components

### 1. WhatsApp Integration Layer
**Location**: `src/whatsapp/`

#### WhatsApp Handler (`handler.py`)
- **Technology**: Selenium WebDriver + Chrome
- **Functionality**: 
  - WhatsApp Web automation
  - QR code authentication
  - Session persistence
  - Message monitoring
- **Key Features**:
  - Auto-reconnection mechanism
  - Message queue processing
  - File download handling

#### Message Manager (`message_manager.py`)
- **Technology**: AsyncIO + Python queues
- **Functionality**:
  - Real-time message processing
  - File attachment handling
  - Response coordination
- **Architecture Pattern**: Producer-Consumer with async queues

### 2. AI Processing Layer
**Location**: `src/ai/`

#### DeepSeek Client (`deepseek_client.py`)
- **Technology**: OpenAI-compatible API client
- **API Endpoint**: DeepSeek Chat API
- **Features**:
  - Context-aware responses
  - KPPN domain-specific prompts
  - Conversation memory management
  - Error handling & retries

#### Response Generator (`response_generator.py`)
- **Technology**: AsyncIO coordination
- **Functionality**:
  - AI response orchestration
  - Context enrichment
  - Response formatting

### 3. Data Analysis Layer
**Location**: `src/analysis/`

#### Excel Analyzer (`excel_analyzer.py`)
- **Technology**: pandas + openpyxl + xlrd
- **Supported Formats**: .xlsx, .xls, .csv
- **Features**:
  - Automatic schema detection
  - Budget data extraction
  - Data validation & cleaning
  - Summary generation

#### IKPA Calculator (`ikpa_calculator.py`)
- **Technology**: NumPy mathematical operations
- **Calculation Types**:
  - Basic IKPA: `(Realisasi/Pagu) × (100/Target%) × 100%`
  - Weighted IKPA: `Σ(IKPA_i × Weight_i) / Σ(Weight_i)`
- **Performance Categories**: Sangat Baik (≥100%), Baik (80-99%), Cukup (60-79%), Kurang (<60%)

#### Budget Analytics (`budget_analytics.py`)
- **Technology**: pandas statistical operations
- **Features**:
  - Trend analysis
  - Performance comparison
  - Anomaly detection
  - Forecasting support

### 4. Core Business Logic
**Location**: `src/core/`

#### Business Logic Coordinator (`business_logic.py`)
- **Technology**: AsyncIO event loop
- **Architecture Pattern**: Mediator pattern
- **Responsibilities**:
  - Component orchestration
  - Workflow management
  - State coordination
  - Error handling

### 5. Utility Layer
**Location**: `src/utils/`

#### Configuration Manager (`config_manager.py`)
- **Technology**: python-dotenv + JSON
- **Features**:
  - Environment variable management
  - Configuration validation
  - Dynamic reloading

#### File Manager (`file_manager.py`)
- **Technology**: pathlib + asyncio
- **Features**:
  - File upload handling
  - Storage management
  - Cleanup routines

#### Logging (`logging_config.py`)
- **Technology**: loguru
- **Features**:
  - Structured logging
  - Rotation management
  - Multiple output targets

## Data Flow Architecture

### 1. Message Processing Flow
```
WhatsApp Message → Message Queue → Business Logic → AI Processing → Response Generation → WhatsApp Reply
```

### 2. File Analysis Flow
```
Excel File Upload → File Validation → Data Extraction → IKPA Calculation → Analysis Summary → AI Response Generation
```

### 3. Conversation Flow
```
User Input → Context Enrichment → AI API Call → Response Processing → Context Update → User Reply
```

## Technology Stack

### Backend Infrastructure
- **Runtime**: Python 3.13.3
- **Async Framework**: asyncio
- **Web Automation**: Selenium WebDriver 4.34.2
- **AI API**: OpenAI-compatible client 1.98.0

### Data Processing
- **Data Analysis**: pandas 2.3.1
- **Numerical Computing**: NumPy 2.3.2
- **Excel Processing**: openpyxl 3.1.2, xlrd 2.0.2
- **HTTP Client**: requests 2.31.0

### Utilities & Infrastructure
- **Logging**: loguru 0.7.3
- **Environment**: python-dotenv 1.0.0
- **Database**: SQLAlchemy 2.0.42 (for future features)
- **Web Framework**: Flask 3.1.1 (for webhooks)

## Deployment Architecture

### Development Environment
```
├── bob-narsum/
│   ├── src/                 # Source code
│   ├── venv/               # Python virtual environment
│   ├── devfile/            # Test data files
│   ├── session/            # WhatsApp session storage
│   ├── logs/               # Application logs
│   ├── uploads/            # Uploaded files storage
│   └── .env                # Environment configuration
```

### Production Deployment
- **Server Requirements**: Linux/macOS with GUI support
- **Browser**: Chrome/Chromium for WhatsApp Web
- **Network**: Stable internet for WhatsApp & AI API
- **Storage**: 2GB+ for files and logs
- **Memory**: 4GB+ RAM recommended

## Security Considerations

### Data Privacy
- **Local Processing**: All Excel files processed locally
- **No Cloud Storage**: Files not uploaded to external services
- **API Security**: Only analysis summaries sent to DeepSeek API
- **Session Security**: WhatsApp sessions encrypted locally

### API Security
- **Environment Variables**: API keys stored in .env
- **Request Validation**: Input sanitization and validation
- **Rate Limiting**: Built-in API call throttling
- **Error Handling**: Sensitive data not logged

## Performance Characteristics

### Scalability
- **Concurrent Processing**: AsyncIO for non-blocking operations
- **Memory Optimization**: Streaming file processing
- **Response Time**: <5 seconds for typical analysis
- **File Size Limit**: 50MB Excel files supported

### Reliability
- **Auto-reconnection**: WhatsApp session recovery
- **Error Recovery**: Graceful degradation on failures
- **Logging**: Comprehensive error tracking
- **Health Monitoring**: Built-in system checks

## Integration Points

### External APIs
1. **DeepSeek AI API**
   - Endpoint: `https://api.deepseek.com/v1/chat/completions`
   - Authentication: Bearer token
   - Rate Limit: Standard API limits

2. **WhatsApp Web**
   - Protocol: WebSocket + HTTP
   - Authentication: QR code scan
   - Session: Browser-based persistence

### Data Formats
1. **Excel Input**
   - Formats: .xlsx, .xls, .csv
   - Required Columns: Pagu, Realisasi, Bagian Anggaran
   - Optional: Periode, Target, Keterangan

2. **API Response**
   - Format: JSON
   - Content: Analysis summary + recommendations
   - Language: Indonesian

## Monitoring & Observability

### Logging Strategy
```
├── logs/
│   ├── bob_narsum.log          # Main application log
│   ├── whatsapp_handler.log    # WhatsApp operations
│   ├── ai_client.log           # AI API interactions
│   └── analysis.log            # Data analysis operations
```

### Health Checks
- WhatsApp connection status
- DeepSeek API availability
- File processing queue status
- Memory and disk usage

### Performance Metrics
- Message processing latency
- File analysis duration
- AI response time
- Error rates by component

## Future Architecture Considerations

### Scalability Enhancements
1. **Database Integration**: PostgreSQL for conversation history
2. **Cache Layer**: Redis for frequently accessed data
3. **Load Balancing**: Multiple bot instances
4. **Message Queue**: RabbitMQ for enterprise deployment

### Feature Extensions
1. **Multi-KPPN Support**: Tenant-based architecture
2. **Dashboard Interface**: Web-based monitoring
3. **API Gateway**: REST API for external integrations
4. **Advanced Analytics**: Machine learning predictions

### Security Enhancements
1. **Authentication**: User-based access control
2. **Encryption**: End-to-end message encryption
3. **Audit Trail**: Comprehensive action logging
4. **Compliance**: Government security standards

---

## Architecture Decision Records (ADRs)

### ADR-001: WhatsApp Web vs WhatsApp Business API
**Decision**: Use WhatsApp Web automation with Selenium
**Rationale**: 
- Lower cost (no API fees)
- Faster implementation
- Suitable for single-instance deployment
- Government environments may have API restrictions

### ADR-002: DeepSeek vs OpenAI
**Decision**: Use DeepSeek AI API
**Rationale**:
- Cost-effective for Indonesian language
- Good performance for domain-specific tasks
- API compatibility with OpenAI client
- Suitable for government budget constraints

### ADR-003: AsyncIO vs Threading
**Decision**: Use AsyncIO for concurrency
**Rationale**:
- Better for I/O-bound operations
- Lower memory overhead
- Easier debugging and error handling
- Native Python 3.13+ support

### ADR-004: Local vs Cloud File Processing
**Decision**: Process files locally
**Rationale**:
- Data privacy and security
- Government compliance requirements
- No dependency on external services
- Faster processing for large files

---

**Architecture Version**: 1.0  
**Last Updated**: August 4, 2024  
**Developed for**: KPPN Balige  
**Status**: Production Ready

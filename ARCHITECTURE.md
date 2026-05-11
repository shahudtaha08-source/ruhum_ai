# RuhumAI System Architecture

## Overview
RuhumAI is a modular, offline-first AI assistant built with stability and extensibility as core principles.

## Core Architecture Principles

### 1. Offline-First Design
- **No External Dependencies**: All functionality works without internet
- **Local Data Storage**: All user data stays on local filesystem
- **Self-Contained**: Complete system in single directory
- **Privacy-Focused**: Zero data transmission to external services

### 2. Modular Architecture
- **Separation of Concerns**: Clear boundaries between components
- **Plugin System**: Extensible functionality without core changes
- **Manager Pattern**: Dedicated managers for each domain
- **Singleton Pattern**: Consistent state management

### 3. Stability & Reliability
- **Resource Monitoring**: Active memory and performance tracking
- **Automatic Maintenance**: Background cleanup and optimization
- **Atomic Operations**: Data integrity through atomic file writes
- **Error Recovery**: Graceful degradation and recovery mechanisms

---

## System Components

### Core Layer

#### Flask Server (`server.py`)
**Purpose**: Main application server and API gateway
**Responsibilities**:
- HTTP request handling and routing
- CORS configuration for web access
- Background thread management
- System initialization and shutdown

**Key Endpoints**:
- `/api/chat/*`: AI conversation endpoints
- `/api/tasks/*`: Task management
- `/api/reminders/*`: Reminder system
- `/api/system/*`: System diagnostics and maintenance

#### Stability Manager (`stability_manager.py`)
**Purpose**: System health monitoring and maintenance
**Components**:
- `StabilityManager` class with monitoring capabilities
- Memory usage tracking via psutil
- Log rotation and cleanup
- Chat history trimming
- Statistics tracking (conversations, reminders, maintenance runs)
- Automatic background maintenance

#### Backup Manager (`backup_manager.py`)
**Purpose**: Data backup and recovery system
**Components**:
- ZIP-based backup creation
- Selective file backup (memory, tasks, reminders, settings)
- Rollback-safe restoration with dry-run support
- Automatic old backup cleanup
- Corruption-resistant recovery

### Intelligence Layer

#### Assistant (`assistant.py`)
**Purpose**: AI response generation and contextual intelligence
**Components**:
- Prompt building with user context
- Productivity-aware responses (task and reminder awareness)
- Lightweight continuity handling
- Memory integration for personalized responses

#### Intent Router (`core/intent_router.py`)
**Purpose**: Message classification and routing
**Components**:
- Rule-based intent detection
- Plugin routing for specialized commands
- Automation execution for system actions
- Fallback to AI model for complex queries

### Productivity Layer

#### Task Manager (`task_manager.py`)
**Purpose**: Personal task and goal management
**Components**:
- CRUD operations for tasks
- Priority and category management
- Due date tracking
- Completion status handling

#### Reminder System (`productivity/reminders.py`)
**Purpose**: Time-based notifications and alerts
**Components**:
- Reminder creation and management
- Due date checking
- Notification triggering
- Snooze functionality

#### Scheduler (`productivity/scheduler.py`)
**Purpose**: Recurring reminder patterns
**Components**:
- Pattern-based scheduling (daily, weekly, monthly)
- Execution tracking and history
- Active/inactive schedule management

### Voice Layer

#### Voice Manager (`voice/voice_manager.py`)
**Purpose**: Speech input/output coordination
**Components**:
- STT (Speech-to-Text) integration
- TTS (Text-to-Speech) integration
- Voice state management
- Audio device handling

### Data Layer

#### Memory System (`memory.py`)
**Purpose**: Persistent data storage and retrieval
**Components**:
- JSON-based storage with atomic writes
- Long-term and short-term memory separation
- Corruption recovery mechanisms
- Memory summarization for efficiency

#### Notification System (`productivity/notifications.py`)
**Purpose**: User notification management
**Components**:
- Local notification creation and display
- Read/unread status tracking
- Notification history and cleanup

### Frontend Layer

#### Web Interface (`frontend/`)
**Purpose**: User interaction and visualization
**Components**:
- Responsive HTML/CSS interface
- JavaScript for dynamic interactions
- Assistant orb with state animations
- Voice interaction controls
- Task and reminder displays

### Plugin System

#### Plugin Manager (`plugin_manager.py`)
**Purpose**: Extensible functionality through plugins
**Components**:
- Plugin loading and validation
- Execution sandboxing
- Plugin discovery and management
- Error isolation and recovery

## Data Flow

1. **User Input** → Flask Server → Intent Router
2. **Intent Classification** → Plugin/Automation/Assistant routing
3. **Response Generation** → Memory update → Frontend display
4. **Background Maintenance** → Stability monitoring → Automatic cleanup
5. **Backup Operations** → ZIP creation → Safe storage

## Reliability Features

- **Atomic File Operations**: Prevent data corruption
- **Background Monitoring**: Continuous system health checks
- **Automatic Recovery**: Self-healing from common issues
- **Resource Limits**: Prevent runaway memory/file growth
- **Backup Safety**: Rollback-capable data protection
- **Error Isolation**: Component failures don't crash the system

## Performance Characteristics

- **Lightweight**: Minimal CPU/memory footprint
- **Responsive**: Sub-second response times for local operations
- **Scalable**: Handles growing data through automatic cleanup
- **Efficient**: Optimized for long-running sessions
- **Offline**: Zero network dependency for core functionality
- Automatic cleanup scheduling
- Log rotation and file size management

**Key Features**:
- Memory pressure detection
- Automatic data cleanup (chat history, reminders, schedules)
- Log rotation at 10MB thresholds
- Background maintenance every 4 hours

### Productivity Layer

#### Task Manager (`productivity/tasks.py`)
**Purpose**: Todo and task organization
**Features**:
- Categorized task management
- Priority levels and due dates
- Completion tracking
- Statistics and reporting

#### Reminder System (`productivity/reminders.py`)
**Purpose**: Time-based notifications and alerts
**Features**:
- Flexible reminder creation
- Snooze functionality
- Category-based organization
- Automatic cleanup of old completed reminders

#### Scheduler (`productivity/scheduler.py`)
**Purpose**: Automated recurring tasks
**Features**:
- Pattern-based scheduling (daily, weekly, monthly)
- Execution history tracking
- Active/inactive schedule management
- Automatic cleanup of old execution records

#### Study Planner (`study_planner.py`)
**Purpose**: Educational progress tracking
**Features**:
- Subject and topic organization
- Progress tracking and analytics
- Study session logging
- Achievement milestones

### AI & Intelligence Layer

#### Assistant Core (`assistant.py`)
**Purpose**: Main AI conversation logic
**Features**:
- LLM integration via Ollama
- Conversation context management
- Intent recognition and routing
- Response generation and formatting

#### Document Brain (`document_brain.py`)
**Purpose**: Learning from user documents
**Features**:
- Document ingestion and parsing
- Knowledge extraction and storage
- Context-aware information retrieval
- Document search and summarization

#### Intent Router (`core/intent_router.py`)
**Purpose**: Request classification and routing
**Features**:
- Natural language intent detection
- Command routing to appropriate managers
- Fallback handling for unknown requests
- Context preservation across interactions

#### Model Provider (`core/model_provider.py`)
**Purpose**: LLM abstraction and management
**Features**:
- Multiple model support framework
- Request/response formatting
- Error handling and retry logic
- Performance monitoring

### Voice & Interaction Layer

#### Voice Manager (`voice.py`)
**Purpose**: Speech input/output handling
**Components**:
- Speech-to-text (STT) via SpeechRecognition
- Text-to-speech (TTS) via pyttsx3
- Audio device management
- Voice command processing

**Features**:
- Press-to-talk interface
- Voice activity detection
- Audio feedback and confirmation
- Error handling for audio issues

### Data Persistence Layer

#### Memory System (`memory.py`)
**Purpose**: Conversation and knowledge storage
**Features**:
- JSON-based persistence with atomic writes
- Corruption recovery mechanisms
- Memory limits and cleanup
- Structured data organization

**Data Stores**:
- `chat_memory.json`: Conversation history
- `assistant_memory.json`: AI context and preferences
- `knowledge_memory.json`: Learned information
- `tasks.json`: Task and todo data

#### Configuration Management
**Purpose**: System settings and preferences
**Features**:
- Runtime configuration loading
- Default value handling
- Configuration validation
- Dynamic reconfiguration support

### Plugin System (`plugin_manager.py`)

#### Architecture
- **Plugin Discovery**: Automatic plugin loading from `plugins/` directory
- **Interface Definition**: Standardized plugin API
- **Lifecycle Management**: Load, initialize, execute, cleanup
- **Error Isolation**: Plugin failures don't affect core system

#### Plugin Interface
```python
class RuhumPlugin:
    PLUGIN_NAME = "required"
    PLUGIN_DESCRIPTION = "required"

    def initialize(self) -> bool:
        """Setup plugin resources"""

    def execute(self, command: str, **kwargs) -> dict:
        """Execute plugin functionality"""

    def cleanup(self):
        """Release plugin resources"""
```

### Frontend Layer

#### Web Interface (`frontend/`)
**Components**:
- `index.html`: Main application interface
- `script.js`: Client-side logic and API communication
- `style.css`: Responsive styling and theming
- `voice.js`: Voice interaction controls

**Features**:
- Single-page application design
- Real-time updates via polling
- Responsive mobile-friendly interface
- Voice control integration

---

## Data Flow Architecture

### Request Processing Flow
1. **HTTP Request** → Flask Server
2. **Intent Analysis** → Intent Router
3. **Command Routing** → Appropriate Manager
4. **Processing** → Business Logic Execution
5. **Response Generation** → Result Formatting
6. **HTTP Response** → Client

### Voice Interaction Flow
1. **Audio Input** → Voice Manager (STT)
2. **Text Conversion** → Speech Recognition
3. **Intent Processing** → Assistant Core
4. **Response Generation** → AI Model
5. **Audio Output** → Voice Manager (TTS)

### Maintenance Flow
1. **Timer Trigger** → Background Thread
2. **Health Check** → Stability Manager
3. **Cleanup Execution** → Data Managers
4. **Log Rotation** → File System
5. **Status Update** → Diagnostics API

---

## Security Architecture

### Data Protection
- **Local Storage**: All data remains on user device
- **No Transmission**: Zero external data sharing
- **File Permissions**: Appropriate access controls
- **Atomic Writes**: Prevent data corruption

### Access Control
- **Local Network**: Web interface accessible on local network
- **No Authentication**: Trust-based local access
- **Process Isolation**: Separate processes for security
- **Resource Limits**: Prevent resource exhaustion

### Error Handling
- **Graceful Degradation**: System continues with reduced functionality
- **Error Logging**: Comprehensive error tracking
- **Recovery Mechanisms**: Automatic error recovery where possible
- **User Notification**: Clear error communication

---

## Performance Characteristics

### Resource Usage
- **Memory**: ~18MB base usage, scales with conversation history
- **Storage**: Minimal, JSON files with automatic cleanup
- **CPU**: Low usage, spikes during AI inference
- **Network**: Zero external network requirements

### Scalability Limits
- **Concurrent Users**: Limited by local hardware
- **Data Volume**: Automatic cleanup prevents unbounded growth
- **Session Length**: Designed for continuous 24/7 operation
- **Plugin Count**: Limited by system resources

### Monitoring Points
- **Memory Usage**: Tracked via psutil
- **File Sizes**: Monitored for all data stores
- **Response Times**: API endpoint performance
- **Error Rates**: Exception tracking and reporting

---

## Deployment Architecture

### Single Directory Deployment
- **Self-Contained**: All files in one directory
- **Portable**: Can run from USB drive
- **No Installation**: Just execute Python scripts
- **Cross-Platform**: Windows/Linux/Mac support

### Startup Sequence
1. **Dependency Check** → Verify Python and packages
2. **Model Loading** → Initialize Ollama models
3. **System Initialization** → Load managers and plugins
4. **Background Tasks** → Start maintenance threads
5. **Server Start** → Begin HTTP listening
6. **Health Check** → Verify system readiness

### Shutdown Sequence
1. **Signal Handling** → Graceful shutdown request
2. **Background Cleanup** → Stop maintenance threads
3. **Data Flush** → Ensure all data written
4. **Resource Release** → Close connections and files
5. **Logging** → Final status logging

---

## Future Architecture Evolution

### Planned Enhancements
- **Database Backend**: Optional SQLite/PostgreSQL support
- **Microservices**: Component separation for scalability
- **API Gateway**: Enhanced request routing and middleware
- **Monitoring Dashboard**: Real-time system visualization

### Extensibility Points
- **Plugin API**: Expandable plugin system
- **Model Providers**: Multiple LLM backend support
- **Data Connectors**: External data source integration
- **UI Themes**: Customizable interface options

---

*Architecture Documentation Last Updated: 2026-05-11*</content>
<parameter name="filePath">c:\Users\shahu\OneDrive\RuhumAI\ARCHITECTURE.md
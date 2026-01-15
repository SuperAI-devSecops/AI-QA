from flask import Flask, render_template_string, request, jsonify
from src.qa_agent import TanakhQAAgent
from src.vector_store import VectorStore
from src.database import ChatDatabase
from src.document_processor import DocumentProcessor
import os


# HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Tanakh Q&A Agent</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            height: 100vh;
            display: flex;
            background-color: #f5f5f5;
        }
        
        /* Sidebar */
        .sidebar {
            width: 260px;
            background: #202123;
            color: white;
            display: flex;
            flex-direction: column;
            border-right: 1px solid #444;
        }
        
        .sidebar-header {
            padding: 15px;
            border-bottom: 1px solid #444;
        }
        
        .new-chat-btn {
            width: 100%;
            padding: 12px;
            background: #343541;
            color: white;
            border: 1px solid #565869;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.2s;
        }
        
        .new-chat-btn:hover {
            background: #40414f;
        }
        
        .chat-list {
            flex: 1;
            overflow-y: auto;
            padding: 10px;
        }
        
        .chat-item {
            padding: 12px;
            margin-bottom: 5px;
            background: #343541;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.2s;
            position: relative;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        
        .chat-item:hover {
            background: #40414f;
        }
        
        .chat-item.active {
            background: #40414f;
        }
        
        .chat-item .delete-btn {
            position: absolute;
            right: 8px;
            top: 50%;
            transform: translateY(-50%);
            background: #d73a49;
            border: none;
            color: white;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            cursor: pointer;
            display: none;
        }
        
        .chat-item:hover .delete-btn {
            display: block;
        }
        
        .chat-date {
            font-size: 11px;
            color: #8e8ea0;
            margin-top: 4px;
        }
        
        /* Main content */
        .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            max-width: 1200px;
            margin: 0 auto;
            width: 100%;
        }
        
        .header {
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .chat-container {
            flex: 1;
            background: white;
            margin: 20px;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            display: flex;
            flex-direction: column;
        }
        
        .messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #fafafa;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        
        .message {
            margin-bottom: 20px;
            padding: 15px;
            border-radius: 8px;
            max-width: 80%;
            animation: fadeIn 0.3s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .user-message {
            background: #667eea;
            color: white;
            margin-left: auto;
            text-align: right;
        }
        .message-time {
        font-size: 11px;
        color: #888;
        margin-top: 5px;
        font-style: italic;
        }

        .user-message .message-time {
            color: #ddd;
        }
        .assistant-message {
            background: white;
            border: 1px solid #e0e0e0;
        }
        
        .sources {
            margin-top: 10px;
            padding: 10px;
            background: #f0f0f0;
            border-radius: 5px;
            font-size: 0.9em;
        }
        
        .input-area {
            display: flex;
            gap: 10px;
        }
        
        #user-input {
            flex: 1;
            padding: 15px;
            border: 2px solid #667eea;
            border-radius: 8px;
            font-size: 16px;
        }
        
        button {
            padding: 15px 30px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        
        button:hover {
            background: #5568d3;
        }
        
        .loading {
            text-align: center;
            color: #667eea;
            font-style: italic;
        }
        
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: #2a2b32;
        }
        
        ::-webkit-scrollbar-thumb {
            background: #565869;
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: #6e6f7e;
        }
    </style>
</head>
<body>
    <!-- Sidebar -->
    <div class="sidebar">
        <div class="sidebar-header">
            <button class="new-chat-btn" onclick="createNewChat()">+ New Chat</button>
        </div>
        <div class="chat-list" id="chat-list">
            <!-- Chat history will be loaded here -->
        </div>
    </div>

    <!-- Main Content -->
    <div class="main-content">
        <div class="header">
            <h1>🕎 Tanakh Q&A Agent</h1>
            <p>Ask questions about the Hebrew Bible based on the provided text</p>
        </div>
        
        <div class="chat-container">
            <div class="messages" id="messages">
                <div class="message assistant-message">
                    <strong>Assistant:</strong> Hello! I'm here to answer your questions about the Tanakh based on the provided text. 
                    What would you like to know?
                </div>
            </div>
            
            <div class="input-area">
                <input type="text" id="user-input" placeholder="Ask a question..." 
                       onkeypress="if(event.key==='Enter') sendMessage()">
                <button onclick="sendMessage()">Send</button>
            </div>
        </div>
    </div>

    <script>
        let currentChatId = null;
        let messageCounter = 0;
        
        // Load chat history on startup
        window.onload = function() {
            loadChatList();
        };
        
        async function loadChatList() {
            try {
                const response = await fetch('/chats');
                const data = await response.json();
                
                const chatList = document.getElementById('chat-list');
                chatList.innerHTML = '';
                
                data.chats.forEach(chat => {
                    const chatItem = document.createElement('div');
                    chatItem.className = 'chat-item';
                    if (chat.id === currentChatId) {
                        chatItem.classList.add('active');
                    }
                    
                    const date = new Date(chat.updated_at);
                    const dateStr = date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
                    
                    chatItem.innerHTML = `
                        <div onclick="loadChat(${chat.id})">${chat.title}</div>
                        <div class="chat-date">${dateStr}</div>
                        <button class="delete-btn" onclick="deleteChat(${chat.id}, event)">Delete</button>
                    `;
                    
                    chatList.appendChild(chatItem);
                });
            } catch (error) {
                console.error('Error loading chats:', error);
            }
        }
        
                async function createNewChat() {
            try {
                const response = await fetch('/chat/new', { method: 'POST' });
                const data = await response.json();
                
                currentChatId = data.chat_id;  // This sets it in JS
                
                // Clear messages
                document.getElementById('messages').innerHTML = `
                    <div class="message assistant-message">
                        <strong>Assistant:</strong> Hello! What would you like to know?
                    </div>
                `;
                
                messageCounter = 0;
                loadChatList();
            } catch (error) {
                console.error('Error creating new chat:', error);
            }
        }
            async function loadChat(chatId) {
            try {
                const response = await fetch(`/chat/${chatId}`);
                const data = await response.json();
                
                currentChatId = chatId;
                
                const messagesDiv = document.getElementById('messages');
                messagesDiv.innerHTML = '';
                
                data.messages.forEach(msg => {
                    if (msg.role === 'user') {
                        addMessage(msg.content, 'user', null, false, msg.created_at);
                    } else if (msg.role === 'assistant') {
                        addMessage(msg.content, 'assistant', msg.sources, false, msg.created_at);
                    }
                });
                
                loadChatList();
            } catch (error) {
                console.error('Error loading chat:', error);
            }
        }  
        async function deleteChat(chatId, event) {
            event.stopPropagation();
            
            if (!confirm('Delete this chat?')) return;
            
            try {
                await fetch(`/chat/${chatId}`, { method: 'DELETE' });
                
                if (chatId === currentChatId) {
                    await createNewChat();
                } else {
                    loadChatList();
                }
            } catch (error) {
                console.error('Error deleting chat:', error);
            }
        }
        
        async function sendMessage() {
            const input = document.getElementById('user-input');
            const question = input.value.trim();
            
            if (!question) return;
            
            addMessage(question, 'user');
            input.value = '';
            
            const loadingId = addMessage('Thinking...', 'loading');
            
            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({question: question})
                });
                
                const data = await response.json();
                
                const loadingMsg = document.getElementById(loadingId);
                if (loadingMsg) loadingMsg.remove();
                
                addMessage(data.answer, 'assistant', data.sources);
                
                currentChatId = data.chat_id;
                loadChatList();
            } catch (error) {
                const loadingMsg = document.getElementById(loadingId);
                if (loadingMsg) loadingMsg.remove();
                addMessage('Error: ' + error.message, 'assistant');
            }
        }
        
            function addMessage(text, type, sources = null, scroll = true, timestamp = null) {
            const messagesDiv = document.getElementById('messages');
            const messageDiv = document.createElement('div');
            const messageId = 'msg-' + (++messageCounter);
            messageDiv.id = messageId;
            
            if (type === 'loading') {
                messageDiv.className = 'loading';
                messageDiv.textContent = text;
            } else {
                messageDiv.className = 'message ' + 
                    (type === 'user' ? 'user-message' : 'assistant-message');
                
                const label = type === 'user' ? 'You' : 'Assistant';
                const time = timestamp ? new Date(timestamp) : new Date();
                const timeStr = time.toLocaleTimeString();
                
                messageDiv.innerHTML = `
                    <strong>${label}:</strong> ${text.replace(/\\n/g, '<br>')}
                    <div class="message-time">${timeStr}</div>
                `;
                
                if (sources && sources.length > 0) {
                    const sourcesDiv = document.createElement('div');
                    sourcesDiv.className = 'sources';
                    sourcesDiv.innerHTML = '<strong>Sources:</strong><br>' + 
                        sources.map(s => `Page ${s.page}`).join(', ');
                    messageDiv.appendChild(sourcesDiv);
                }
            }
            
            messagesDiv.appendChild(messageDiv);
            if (scroll) {
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }
            
            return messageId;
        }
    </script>
</body>
</html>
"""

app = Flask(__name__)

# Global agent instance
agent = None
db = ChatDatabase()
current_chat_id = None
def initialize_agent():
    """Initialize the Q&A agent with the PDF."""
    global agent
    
    pdf_path = os.path.join('data', 'hebrew_bible.pdf')
    
    # Initialize components
    vector_store = VectorStore()
    
    # Load documents if vector store is empty
    if vector_store.is_empty():
        print("Vector store is empty. Loading documents...")
        processor = DocumentProcessor()
        chunks = processor.load_pdf(pdf_path)
        print(f"Got {len(chunks)} chunks, now adding to vector store...")
        vector_store.add_documents(chunks)
        print("Vector store populated!")
    else:
        print("Using existing vector store")
    
    agent = TanakhQAAgent(vector_store)
    print("Agent initialized successfully!")
@app.route('/')
def index():
    """Render the main page."""
    return render_template_string(HTML_TEMPLATE)


@app.route('/ask', methods=['POST'])
def ask():
    """Handle question requests."""
    global current_chat_id
    
    data = request.json
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    # Create new chat if none exists
    is_first_message = current_chat_id is None
    if is_first_message:
        # Generate title from first question BEFORE creating chat
        title = db.generate_title(question)
        current_chat_id = db.create_chat(title)
    
    # Get answer
    result = agent.ask(question)
    
    # Save to database
    db.add_message(current_chat_id, 'user', question)
    db.add_message(current_chat_id, 'assistant', result['answer'], result['sources'])
    
    return jsonify({
        'answer': result['answer'],
        'sources': result['sources'],
        'chat_id': current_chat_id
    })

@app.route('/reset', methods=['POST'])
def reset():
    """Reset conversation history."""
    global current_chat_id
    agent.reset_conversation()
    current_chat_id = None
    return jsonify({'status': 'success'})

@app.route('/chats', methods=['GET'])
def get_chats():
    """Get list of all chats."""
    chats = db.get_chats()
    return jsonify({'chats': chats})


@app.route('/chat/new', methods=['POST'])
def new_chat():
    """Create a new chat."""
    global current_chat_id
    current_chat_id = None  # Reset to None, will be created on first message
    agent.reset_conversation()
    return jsonify({'chat_id': None})

@app.route('/chat/<int:chat_id>', methods=['GET'])
def load_chat(chat_id):
    """Load a specific chat."""
    global current_chat_id
    current_chat_id = chat_id
    messages = db.get_messages(chat_id)
    agent.reset_conversation()
    
    # Rebuild conversation history
    for msg in messages:
        if msg['role'] in ['user', 'assistant']:
            agent.conversation_history.append({
                'role': msg['role'],
                'content': msg['content']
            })
    
    return jsonify({'messages': messages})

@app.route('/chat/<int:chat_id>', methods=['DELETE'])
def delete_chat_route(chat_id):
    """Delete a chat."""
    db.delete_chat(chat_id)
    return jsonify({'status': 'deleted'})
def run_web_interface(port=5000):
    """Run the web interface."""
    initialize_agent()
    print(f"\n🚀 Starting web interface on http://localhost:{port}")
    print("Press Ctrl+C to stop\n")
    app.run(debug=False, port=port)
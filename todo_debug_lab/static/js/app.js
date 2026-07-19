const API_BASE = '/api';

class App {
    constructor() {
        this.token = localStorage.getItem('token');
        this.categories = [];
        this.todos = [];
        this.currentCategoryId = null;
        this.searchQuery = '';
        this.statusFilter = '';
        this.init();
    }

    init() {
        if (this.token) {
            this.showDashboard();
            this.fetchCategories();
            this.fetchTodos();
        } else {
            this.showAuth();
        }
    }

    // Custom Alert
    customAlert(msg) {
        document.getElementById('alert-message').innerText = msg;
        document.getElementById('alert-modal').classList.remove('hidden');
    }

    // Auth & Navigation
    showAuth() {
        document.getElementById('auth-section').classList.remove('hidden');
        document.getElementById('dashboard-section').classList.add('hidden');
    }

    showDashboard() {
        document.getElementById('auth-section').classList.add('hidden');
        document.getElementById('dashboard-section').classList.remove('hidden');
    }

    switchAuthTab(tab) {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.auth-form').forEach(f => f.classList.add('hidden'));
        
        if (tab === 'login') {
            document.querySelector('.tab-btn:nth-child(1)').classList.add('active');
            document.getElementById('login-form').classList.remove('hidden');
        } else {
            document.querySelector('.tab-btn:nth-child(2)').classList.add('active');
            document.getElementById('register-form').classList.remove('hidden');
        }
        document.getElementById('auth-error').innerText = '';
    }

    async apiCall(endpoint, method = 'GET', body = null) {
        const headers = { 'Content-Type': 'application/json' };
        if (this.token) headers['Authorization'] = `Token ${this.token}`;

        const options = { method, headers };
        if (body) options.body = JSON.stringify(body);

        const response = await fetch(`${API_BASE}${endpoint}`, options);
        if (!response.ok) {
            if (response.status === 401) this.handleLogout();
            throw await response.json();
        }
        return response.status !== 204 ? await response.json() : null;
    }

    async handleLogin(e) {
        e.preventDefault();
        const username = document.getElementById('login-username').value;
        const password = document.getElementById('login-password').value;
        
        try {
            const data = await this.apiCall('/auth/login/', 'POST', { username, password });
            this.token = data.token;
            localStorage.setItem('token', this.token);
            this.init();
        } catch (err) {
            document.getElementById('auth-error').innerText = err.error || 'Login failed';
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        const username = document.getElementById('register-username').value;
        const password = document.getElementById('register-password').value;
        
        try {
            const data = await this.apiCall('/auth/register/', 'POST', { username, password });
            this.token = data.token;
            localStorage.setItem('token', this.token);
            this.init();
        } catch (err) {
            const errorText = err.detail ? '401 Unauthorized' : 'Registration failed. Try a different username.';
            document.getElementById('auth-error').innerText = errorText;
        }
    }

    async handleLogout() {
        if (this.token) {
            try { await this.apiCall('/auth/logout/', 'POST'); } catch(e) {}
        }
        this.token = null;
        localStorage.removeItem('token');
        this.showAuth();
    }

    // Categories
    async fetchCategories() {
        try {
            this.categories = await this.apiCall('/categories/');
            this.renderCategories();
            this.updateCategorySelect();
        } catch (err) {
            console.error('Failed to fetch categories');
        }
    }

    renderCategories() {
        const list = document.getElementById('categories-list');
        list.innerHTML = `
            <li class="category-item ${this.currentCategoryId === null ? 'active' : ''}" 
                onclick="app.selectCategory(null, 'All Tasks')">
                All Tasks
            </li>
        `;
        
        this.categories.forEach(cat => {
            list.innerHTML += `
                <li class="category-item ${this.currentCategoryId === cat.id ? 'active' : ''}" 
                    onclick="app.selectCategory(${cat.id}, '${cat.name}')">
                    ${cat.name}
                </li>
            `;
        });
    }

    selectCategory(id, name) {
        this.currentCategoryId = id;
        document.getElementById('current-category-title').innerText = name;
        this.renderCategories();
        this.fetchTodos();
    }

    showCategoryModal() {
        document.getElementById('category-form').reset();
        document.getElementById('category-error').innerText = '';
        document.getElementById('category-modal').classList.remove('hidden');
    }

    async saveCategory(e) {
        e.preventDefault();
        const name = document.getElementById('category-name').value;
        const btn = document.querySelector('#category-form button[type="submit"]');
        if (btn) btn.disabled = true;
        try {
            await this.apiCall('/categories/', 'POST', { name });
            this.closeModals();
            this.fetchCategories();
        } catch (err) {
            document.getElementById('category-error').innerText = 'Failed to save category. Please try again.';
        } finally {
            if (btn) btn.disabled = false;
        }
    }

    // Todos
    async fetchTodos() {
        try {
            let url = '/todos/';
            const params = new URLSearchParams();
            if (this.currentCategoryId) params.append('category', this.currentCategoryId);
            if (this.statusFilter) params.append('status', this.statusFilter);
            if (this.searchQuery) params.append('search', this.searchQuery);
            
            if (params.toString()) url += `?${params.toString()}`;
            
            this.todos = await this.apiCall(url);
            this.renderTodos();
        } catch (err) {
            console.error('Failed to fetch todos');
        }
    }

    renderTodos() {
        const list = document.getElementById('todos-list');
        list.innerHTML = '';
        
        if (this.todos.length === 0) {
            list.innerHTML = `<p style="text-align:center; color:var(--text-muted); margin-top:2rem;">No tasks found.</p>`;
            return;
        }

        this.todos.forEach(todo => {
            const catName = this.categories.find(c => c.id === todo.category)?.name || 'Unknown';
            list.innerHTML += `
                <li class="todo-item">
                    <div class="todo-content">
                        <h4>${todo.title}</h4>
                        <p>${todo.description || ''}</p>
                        <div class="todo-meta">
                            <span class="badge priority-${todo.priority}">${todo.priority}</span>
                            <span class="badge status-${todo.status}">${todo.status}</span>
                            <span class="badge" style="color:var(--text-muted)">${catName}</span>
                            ${todo.due_date ? `<span class="badge" style="color:var(--text-muted)">Due: ${todo.due_date}</span>` : ''}
                        </div>
                    </div>
                    <div class="todo-actions">
                        <button onclick="app.editTodo(${todo.id})">Edit</button>
                        <button class="delete-btn" onclick="app.deleteTodo(${todo.id})">Del</button>
                    </div>
                </li>
            `;
        });
    }

    handleSearch() {
        this.searchQuery = document.getElementById('search-input').value;
        this.fetchTodos();
    }

    handleFilter() {
        this.statusFilter = document.getElementById('status-filter').value;
        this.fetchTodos();
    }

    showTodoModal() {
        if (this.categories.length === 0) {
            this.customAlert("Please create a category first!");
            return;
        }
        document.getElementById('todo-form').reset();
        document.getElementById('todo-id').value = '';
        document.getElementById('todo-modal-title').innerText = 'New Task';
        
        if (this.currentCategoryId) {
            document.getElementById('todo-category').value = this.currentCategoryId;
        }
        
        document.getElementById('todo-modal').classList.remove('hidden');
    }

    editTodo(id) {
        const todo = this.todos.find(t => t.id === id);
        if (!todo) return;

        document.getElementById('todo-id').value = todo.id;
        document.getElementById('todo-title').value = todo.title;
        document.getElementById('todo-description').value = todo.description || '';
        document.getElementById('todo-due-date').value = todo.due_date || '';
        document.getElementById('todo-category').value = todo.category;
        document.getElementById('todo-priority').value = todo.priority;
        document.getElementById('todo-status').value = todo.status;
        
        document.getElementById('todo-modal-title').innerText = 'Edit Task';
        document.getElementById('todo-modal').classList.remove('hidden');
    }

    async saveTodo(e) {
        e.preventDefault();
        const id = document.getElementById('todo-id').value;
        const data = {
            title: document.getElementById('todo-title').value,
            description: document.getElementById('todo-description').value,
            due_date: document.getElementById('todo-due-date').value || null,
            category: parseInt(document.getElementById('todo-category').value),
            priority: document.getElementById('todo-priority').value,
            status: document.getElementById('todo-status').value
        };

        try {
            if (id) {
                await this.apiCall(`/todos/${id}/`, 'PUT', data);
            } else {
                await this.apiCall('/todos/', 'POST', data);
            }
            this.closeModals();
            this.fetchTodos();
        } catch (err) {
            this.customAlert('Failed to save task');
        }
    }

    async deleteTodo(id) {
        if (!confirm('Are you sure you want to delete this task?')) return;
        try {
            await this.apiCall(`/todos/${id}/`, 'DELETE');
            this.fetchTodos();
        } catch (err) {
            this.customAlert('Failed to delete task');
        }
    }

    updateCategorySelect() {
        const select = document.getElementById('todo-category');
        select.innerHTML = '';
        this.categories.forEach(cat => {
            select.innerHTML += `<option value="${cat.id}">${cat.name}</option>`;
        });
    }

    closeModals() {
        document.querySelectorAll('.modal-backdrop').forEach(m => m.classList.add('hidden'));
    }
}

const app = new App();

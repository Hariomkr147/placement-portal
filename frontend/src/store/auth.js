// src/store/auth.js
import { reactive } from 'vue'

const KEY = "ppa_auth"

// 1. Helper to load initial state from localStorage
const loadInitialState = () => {
  const raw = localStorage.getItem(KEY)
  return raw ? JSON.parse(raw) : { token: null, role: null, user: null }
}

// 2. Create the Reactive State
const state = reactive(loadInitialState())

export default {
  setAuth(token, role, user) {
    // Save to localStorage
    const payload = { token, role, user }
    localStorage.setItem(KEY, JSON.stringify(payload))
    
    // Update reactive state (This triggers Vue components to update!)
    state.token = token
    state.role = role
    state.user = user

    // Keep this just in case you have non-Vue scripts listening
    window.dispatchEvent(new Event("authChanged"))
  },
  
  get() {
    return state
  },
  
  getToken() {
    // Return from the reactive state instead of reading localStorage again
    return state.token 
  },
  
  getRole() {
    return state.role
  },
  
  logout() {
    // Clear localStorage
    localStorage.removeItem(KEY)
    
    // Clear reactive state (This updates the Navbar instantly!)
    state.token = null
    state.role = null
    state.user = null
    
    window.dispatchEvent(new Event("authChanged"))
  }
}
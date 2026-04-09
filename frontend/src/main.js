// src/main.js
import { createApp } from "vue"
import App from "./App.vue"
import router from "./router"
import auth from "./store/auth"
import axios from "axios"
import 'bootstrap/dist/css/bootstrap.min.css'

axios.defaults.baseURL = "http://127.0.0.1:5000"

// interceptor uses auth module
axios.interceptors.request.use((config) => {
  const token = auth.getToken()
  if (token) {
    config.headers.Authorization = "Bearer " + token
  }
  return config
}, (error) => Promise.reject(error))

createApp(App).use(router).mount("#app")
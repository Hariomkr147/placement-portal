<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-5">
        
        <div class="card shadow-sm border-0">
          <div class="card-body p-4">
            <h3 class="text-center mb-4 text-primary fw-bold">Portal Login</h3>
            
            <div class="mb-3">
              <label class="form-label text-muted small">Email Address</label>
              <input v-model="email" type="email" class="form-control" placeholder="Enter your email" />
            </div>
            
            <div class="mb-4">
              <label class="form-label text-muted small">Password</label>
              <input v-model="password" type="password" class="form-control" placeholder="Enter your password" />
            </div>
            
            <button class="btn btn-primary w-100 mb-3 py-2" :disabled="loading" @click="handleLogin">
              <span v-if="loading">Verifying credentials...</span>
              <span v-else>Login</span>
            </button>
            
            <div class="text-center mt-3">
              <p class="mb-0 text-muted">
                Don't have an account? 
                <router-link to="/register" class="text-decoration-none fw-semibold">Register here</router-link>
              </p>
            </div>
            
            <div v-if="errorMessage" class="alert alert-danger mt-4 mb-0 text-center">
              {{ errorMessage }}
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import auth from "../store/auth";

export default {
  name: "LoginView",
  data() {
    return {
      email: "",
      password: "",
      loading: false,
      errorMessage: "" 
    };
  },
  methods: {
    async handleLogin() {
      this.errorMessage = "";
      
      if (!this.email || !this.password) {
        this.errorMessage = "Please enter both email and password.";
        return;
      }
      
      this.loading = true;
      
      try {
        let response = await axios.post("/api/auth/login", {
          email: this.email,
          password: this.password
        });
        
        let token = response.data.access_token;
        let user = response.data.user;
        let role = user.role;
        
        auth.setAuth(token, role, user);
        
        if (role === "admin") {
          this.$router.push("/admin");
        } else if (role === "company") {
          this.$router.push("/company");
        } else if (role === "student") {
          this.$router.push("/student");
        } else {
          this.$router.push("/");
        }
        
      } catch (error) {
        if (error.response && error.response.data && error.response.data.msg) {
          this.errorMessage = error.response.data.msg;
        } else {
          this.errorMessage = "Login failed. Please check your credentials.";
        }
        console.error("Login error:", error);
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>
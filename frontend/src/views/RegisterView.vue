<template>
  <div class="container mt-5 mb-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        
        <div class="card shadow-sm border-0">
          <div class="card-body p-4">
            <h3 class="text-center mb-4 text-primary fw-bold">Create an Account</h3>
            
            <form @submit.prevent="handleRegister">
              
              <div class="mb-3">
                <label class="form-label text-muted small">I am registering as a:</label>
                <select v-model="form.role" class="form-select">
                  <option value="student">Student</option>
                  <option value="company">Company</option>
                </select>
              </div>

              <div class="mb-3">
                <label class="form-label text-muted small">Full Name / Company Name</label>
                <input v-model="form.name" type="text" class="form-control" placeholder="Enter name" required />
              </div>

              <div class="mb-3">
                <label class="form-label text-muted small">Email Address</label>
                <input v-model="form.email" type="email" class="form-control" placeholder="Enter email" required />
              </div>

              <div class="mb-3">
                <label class="form-label text-muted small">Password</label>
                <input v-model="form.password" type="password" class="form-control" placeholder="Create a password" required />
              </div>

              <div v-if="form.role === 'student'" class="p-3 bg-light rounded mb-3 border">
                <h6 class="text-primary mb-3">Student Details</h6>
                
                <div class="row g-2">
                  <div class="col-md-6 mb-2">
                    <label class="form-label text-muted small">College</label>
                    <input v-model="form.college" type="text" class="form-control" placeholder="e.g. NIT" />
                  </div>
                  
                  <div class="col-md-6 mb-2">
                    <label class="form-label text-muted small">Branch</label>
                    <input v-model="form.branch" type="text" class="form-control" placeholder="e.g. CSE" />
                  </div>
                  
                  <div class="col-md-4 mb-2">
                    <label class="form-label text-muted small">CGPA</label>
                    <input v-model.number="form.cgpa" type="number" step="0.01" class="form-control" placeholder="e.g. 8.5" />
                  </div>
                  
                  <div class="col-md-4 mb-2">
                    <label class="form-label text-muted small">Grad Year</label>
                    <input v-model.number="form.grad_year" type="number" class="form-control" placeholder="e.g. 2025" />
                  </div>
                  
                  <div class="col-md-4 mb-2">
                    <label class="form-label text-muted small">Experience (Years)</label>
                    <input v-model.number="form.experience_years" type="number" class="form-control" placeholder="e.g. 0" />
                  </div>
                </div>
              </div>

              <div v-if="form.role === 'company'" class="p-3 bg-light rounded mb-3 border">
                <h6 class="text-primary mb-3">Company Details</h6>
                
                <div class="mb-2">
                  <label class="form-label text-muted small">Website</label>
                  <input v-model="form.website" type="text" class="form-control" placeholder="e.g. www.company.com" />
                </div>
                
                <div class="mb-2">
                  <label class="form-label text-muted small">HR Contact Details</label>
                  <input v-model="form.hr_contact" type="text" class="form-control" placeholder="Phone or HR Email" />
                </div>
              </div>

              <button type="submit" class="btn btn-primary w-100 py-2 mt-2">
                Register Account
              </button>

            </form>

            <div class="text-center mt-3">
              <p class="mb-0 text-muted">
                Already have an account? 
                <router-link to="/login" class="text-decoration-none fw-semibold">Login here</router-link>
              </p>
            </div>

            <div v-if="successMessage" class="alert alert-success mt-4 mb-0 text-center">
              {{ successMessage }}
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

export default {
  name: "RegisterView",
  data() {
    return {
      form: {
        role: "student",
        name: "",
        email: "",
        password: "",
        branch: "",
        cgpa: null,
        grad_year: null,
        college: "",
        experience_years: 0,
        website: "",
        hr_contact: ""
      },
      successMessage: "",
      errorMessage: ""
    };
  },

  methods: {
    async handleRegister() {
      this.errorMessage = "";
      this.successMessage = "";

      try {
        await axios.post("/api/auth/register", this.form);
        
        this.successMessage = "Registration successful! You can now login.";
        this.resetForm();
        
      } catch (error) {
        if (error.response && error.response.data && error.response.data.msg) {
          this.errorMessage = error.response.data.msg;
        } else {
          this.errorMessage = "Registration failed. Please try again.";
        }
        console.error("Registration error:", error);
      }
    },

    resetForm() {
      this.form = {
        role: "student",
        name: "",
        email: "",
        password: "",
        branch: "",
        cgpa: null,
        grad_year: null,
        college: "",
        experience_years: 0,
        website: "",
        hr_contact: ""
      };
    }
  }
};
</script>
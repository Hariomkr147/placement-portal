<template>
  <div class="container mt-4 mb-5">
    
    <div class="p-5 mb-4 bg-light rounded-3 shadow-sm border">
      <div class="container-fluid py-2">
        <h1 class="display-6 fw-bold text-primary">Your Placement Journey Starts Here 🚀</h1>
        <p class="col-md-9 fs-5 text-muted mt-3">
          Discover top companies, explore upcoming placement drives, and land your dream job. Stay prepared and good luck!
        </p>
      </div>
    </div>

    <div v-if="!isLogged" class="text-center py-5 border rounded-3 bg-white shadow-sm">
      <h3 class="h4 text-dark mb-3">Ready to find your dream job?</h3>
      <p class="text-muted mb-4">Please log in or register to view and apply for upcoming placement drives.</p>
      <router-link to="/login" class="btn btn-primary me-2 px-4">Login</router-link>
      <router-link to="/register" class="btn btn-outline-primary px-4">Register</router-link>
    </div>

    <div v-else>
      <div class="d-flex justify-content-between align-items-center mb-4 border-bottom pb-2">
        <h2 class="h4 mb-0 text-dark">Available Opportunities</h2>
        <span v-if="!loading && !error" class="badge bg-primary rounded-pill fs-6">
          {{ drives.length }} {{ drives.length === 1 ? 'Drive' : 'Drives' }}
        </span>
      </div>

      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="text-muted mt-3 fw-semibold">Fetching the latest opportunities...</p>
      </div>

      <div v-else-if="error" class="alert alert-danger shadow-sm text-center py-4" role="alert">
        <h5 class="alert-heading">Oops! Something went wrong.</h5>
        <p class="mb-0">We couldn't load the drives right now. Please try refreshing the page.</p>
        <button class="btn btn-outline-danger mt-3" @click="load">Try Again</button>
      </div>

      <div v-else-if="drives.length === 0" class="alert alert-info shadow-sm text-center py-5" role="alert">
        <h5 class="alert-heading mb-3">No drives available right now</h5>
        <p class="mb-0 text-muted">Check back later! Companies are continuously updating their hiring schedules.</p>
      </div>

      <div v-else class="row g-4">
        <div class="col-12 col-md-6 col-lg-4" v-for="d in drives" :key="d.id">
          <DriveCard :drive="d" :canApply="false" class="h-100 shadow-sm" />
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import axios from 'axios'
import DriveCard from '../components/DriveCard.vue'
import auth from '../store/auth' // Import your auth store

export default {
  name: "HomeView",
  components: { DriveCard },
  data() { 
    return { 
      drives: [], 
      loading: false, // Start false so it doesn't spin while logged out
      error: false,
      isLogged: !!auth.getToken() // Check if user has a token
    } 
  },
  mounted() { 
    // Only fetch data if the user is actually logged in
    if (this.isLogged) {
      this.load() 
    }
  },
  methods: {
    async load() {
      this.loading = true;
      this.error = false;
      
      // Ensure axios is sending the token if your backend requires it
      const token = auth.getToken();
      const config = {
        headers: { Authorization: `Bearer ${token}` }
      };

      try {
        const res = await axios.get('/api/student/drives', config) // Pass the config
        this.drives = res.data
      } catch (e) {
        console.error("Failed to fetch drives:", e)
        this.error = true;
      } finally { 
        this.loading = false 
      }
    }
  }
}
</script>
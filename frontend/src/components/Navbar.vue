<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm sticky-top">
    <div class="container">
      
      <router-link class="navbar-brand fw-bold text-primary d-flex align-items-center" to="/">
        <span class="me-2">🎓</span> Placement Portal
      </router-link>

      <button class="navbar-toggler border-0" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu" aria-controls="navMenu" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>

      <div class="collapse navbar-collapse" id="navMenu">
        <ul class="navbar-nav me-auto mb-2 mb-lg-0 fw-medium">
          <li class="nav-item">
            <router-link class="nav-link px-3" active-class="active text-primary" exact to="/">Home</router-link>
          </li>
          <li v-if="role === 'admin'" class="nav-item">
            <router-link class="nav-link px-3" active-class="active text-primary" to="/admin">Admin Dashboard</router-link>
          </li>
          <li v-if="role === 'company'" class="nav-item">
            <router-link class="nav-link px-3" active-class="active text-primary" to="/company">Company Dashboard</router-link>
          </li>
          <li v-if="role === 'student'" class="nav-item">
            <router-link class="nav-link px-3" active-class="active text-primary" to="/student">Student Dashboard</router-link>
          </li>
        </ul>

        <div class="d-flex align-items-center gap-3 mt-3 mt-lg-0">
          <template v-if="!isLogged">
            <router-link class="btn btn-outline-primary px-4 fw-semibold w-100" to="/login">Login</router-link>
            <router-link class="btn btn-primary px-4 fw-semibold w-100" to="/register">Register</router-link>
          </template>
          
          <template v-else>
            <span class="text-muted d-none d-lg-block text-capitalize">
              Hello, <strong>{{ role }}</strong>
            </span>
            <button class="btn btn-danger px-4 fw-semibold w-100" @click="doLogout">Logout</button>
          </template>
        </div>
      </div>

    </div>
  </nav>
</template>

<script>
import auth from "../store/auth"

export default {
  name: "Navbar",
  data() {
    return {
      isLogged: !!auth.getToken(),
      role: auth.getRole()
    }
  },
  mounted() {
    // Listens for the event dispatched from your auth.js file
    window.addEventListener("authChanged", this.updateAuth)
  },
  beforeUnmount() {
    window.removeEventListener("authChanged", this.updateAuth)
  },
  methods: {
    updateAuth() {
      // Updates the UI immediately when login/logout happens
      this.isLogged = !!auth.getToken();
      this.role = auth.getRole();
    },
    doLogout() {
      auth.logout()
      this.$router.push("/login")
    }
  }
}
</script>

<style scoped>
/* Slight hover effect for nav links to make them feel responsive */
.nav-link {
  transition: color 0.2s ease-in-out;
}
.nav-link:hover {
  color: #0d6efd !important; /* Bootstrap primary color */
}
</style>
<template>
  <div class="container mt-4 mb-5">
    
    <div class="d-flex justify-content-between align-items-center mb-4 pb-2 border-bottom">
      <h2 class="text-primary fw-bold mb-0">Admin Dashboard</h2>
      <div class="w-25">
        <input
          v-model="search"
          class="form-control shadow-sm"
          placeholder="Search students or companies..."
          @input="searchUsers"
        />
      </div>
    </div>

    <div class="row mb-4 g-3">
      <div class="col-md-3" v-for="(value, key) in stats" :key="key">
        <div class="card text-center border-0 shadow-sm h-100 bg-light">
          <div class="card-body">
            <h2 class="text-primary fw-bold">{{ value }}</h2>
            <p class="text-capitalize text-muted mb-0 fw-medium">{{ key }}</p>
          </div>
        </div>
      </div>
    </div>

    <ul class="nav nav-tabs mb-4">
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'companies' }" @click="activeTab = 'companies'">🏢 Companies</button>
      </li>
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'drives' }" @click="activeTab = 'drives'">🚀 Drives</button>
      </li>
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'students' }" @click="activeTab = 'students'">🎓 Students</button>
      </li>
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'applications' }" @click="activeTab = 'applications'">📄 Applications</button>
      </li>
    </ul>

    <div class="bg-white p-4 border border-top-0 rounded-bottom shadow-sm">
      
      <div v-if="activeTab === 'companies'">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in companies" :key="c.id">
              <td>{{ c.id }}</td>
              <td class="fw-semibold">{{ c.name }}</td>
              <td>{{ c.email }}</td>
              <td>
                <span v-if="c.blacklisted" class="badge bg-dark">Blacklisted</span>
                <span v-else-if="c.rejected" class="badge bg-danger">Rejected</span>
                <span v-else-if="c.approved" class="badge bg-success">Approved</span>
                <span v-else class="badge bg-warning text-dark">Pending</span>
              </td>
              <td>
                <div v-if="!c.approved && !c.rejected && !c.blacklisted" class="d-inline-block me-2">
                  <button class="btn btn-outline-success btn-sm me-1" @click="approveCompany(c.id)">Approve</button>
                  <button class="btn btn-outline-danger btn-sm" @click="rejectCompany(c.id)">Reject</button>
                </div>
                
                <button v-if="c.blacklisted" class="btn btn-warning btn-sm text-dark" @click="whitelistCompany(c.id)">
                  Whitelist
                </button>
                <button v-else class="btn btn-dark btn-sm" @click="blacklistCompany(c.id)">
                  Blacklist
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'drives'">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Company</th>
              <th>Drive Title</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in drives" :key="d.id">
              <td>{{ d.id }}</td>
              <td class="fw-semibold">{{ d.company_name }}</td>
              <td>{{ d.title }}</td>
              <td>
                <span v-if="d.status === 'approved'" class="badge bg-success">Approved</span>
                <span v-else-if="d.status === 'rejected'" class="badge bg-danger">Rejected</span>
                <span v-else class="badge bg-warning text-dark">Pending</span>
              </td>
              <td>
                <div v-if="d.status !== 'approved' && d.status !== 'rejected'">
                  <button class="btn btn-success btn-sm me-2" @click="approveDrive(d.id)">Approve</button>
                  <button class="btn btn-danger btn-sm" @click="rejectDrive(d.id)">Reject</button>
                </div>
                <div v-else class="text-muted small">
                  No action needed
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'students'">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in students" :key="s.id">
              <td>{{ s.id }}</td>
              <td class="fw-semibold">{{ s.name }}</td>
              <td>{{ s.email }}</td>
              <td>{{ s.branch }}</td>
              <td>{{ s.cgpa }}</td>
              <td>
                <span v-if="s.active === false" class="badge bg-danger">Deactivated</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button v-if="s.active === false" class="btn btn-success btn-sm" @click="activateStudent(s.id)">
                  Reactivate
                </button>
                <button v-else class="btn btn-dark btn-sm" @click="deactivateStudent(s.id)">
                  Deactivate
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'applications'">
        <table class="table table-hover align-middle">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Student</th>
              <th>Company</th>
              <th>Drive</th>
              <th>Status</th>
              <th>Resume</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in applications" :key="a.application_id">
              <td>{{ a.application_id }}</td>
              <td class="fw-semibold">{{ a.student_name }}</td>
              <td>{{ a.company_name }}</td>
              <td>{{ a.drive_title }}</td>
              <td>
                <span class="badge bg-info text-dark">{{ a.status }}</span>
              </td>
              <td>
                <a v-if="a.resume_url" :href="getResumeLink(a.resume_url)" target="_blank" class="btn btn-primary btn-sm">
                  View Resume
                </a>
                <span v-else class="text-muted small">No Resume</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

    </div>
  </div>
</template>

<script>
import axios from "axios"

export default {
  name: "AdminDashboard",
  data() {
    return {
      activeTab: 'companies', 
      stats: {},
      companies: [],
      students: [],
      drives: [],
      applications: [],
      search: ""
    }
  },
  
  mounted() {
    this.forceRemoveBackdrop();
    this.loadAll();
  },
  
  methods: {
    forceRemoveBackdrop() {
      let backdrops = document.querySelectorAll('.modal-backdrop');
      for (let i = 0; i < backdrops.length; i++) {
        backdrops[i].remove();
      }
      document.body.classList.remove('modal-open');
      document.body.style.overflow = '';
      document.body.style.paddingRight = '';
    },

    getResumeLink(url) {
      if (!url) {
        return '#';
      }
      let filename = url.split('/').pop();
      let backendBaseUrl = 'http://localhost:5000'; 
      return `${backendBaseUrl}/api/student/resume/${filename}`;
    },

    async loadAll() {
      await Promise.all([
        this.loadStats(),
        this.getCompanies(),
        this.getStudents(),
        this.getDrives(),
        this.getApplications()
      ]);
    },

    async loadStats() {
      try {
        let res = await axios.get("/api/admin/dashboard");
        this.stats = res.data;
      } catch (err) {
        console.error("Stats error", err);
      }
    },

    async getCompanies() {
      let res = await axios.get("/api/admin/companies");
      this.companies = res.data;
    },

    async getStudents() {
      let res = await axios.get("/api/admin/students");
      this.students = res.data;
    },

    async getDrives() {
      let res = await axios.get("/api/admin/drives");
      this.drives = res.data;
    },

    async getApplications() {
      let res = await axios.get("/api/admin/applications");
      this.applications = res.data;
    },

    async approveCompany(id) {
      await axios.put(`/api/admin/approve_company/${id}`);
      this.loadAll();
    },

    async rejectCompany(id) {
      await axios.put(`/api/admin/reject_company/${id}`);
      this.loadAll();
    },

    async blacklistCompany(id) {
      await axios.put(`/api/admin/blacklist/${id}`);
      alert("Company blacklisted");
      this.loadAll();
    },

    async whitelistCompany(id) {
      await axios.put(`/api/admin/whitelist/${id}`);
      alert("Company whitelisted");
      this.loadAll();
    },

    async approveDrive(id) {
      try {
        await axios.put(`/api/admin/approve_drive/${id}`);
        this.loadAll();
      } catch (err) {
        alert("Failed to approve drive.");
      }
    },

    async rejectDrive(id) {
      try {
        await axios.put(`/api/admin/reject_drive/${id}`);
        this.loadAll();
      } catch (err) {
        alert("Failed to reject drive.");
      }
    },

    async deactivateStudent(id) {
      await axios.put(`/api/admin/deactivate/${id}`);
      alert("Student deactivated");
      this.loadAll();
    },

    async activateStudent(id) {
      await axios.put(`/api/admin/activate/${id}`);
      alert("Student reactivated");
      this.loadAll();
    },

    async searchUsers() {
      if (!this.search) {
        this.loadAll();
        return;
      }
      let res = await axios.get(`/api/admin/search?q=${this.search}`);
      this.students = res.data.students;
      this.companies = res.data.companies;
    }
  }
}
</script>
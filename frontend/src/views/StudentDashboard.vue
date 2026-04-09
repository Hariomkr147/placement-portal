<template>
  <div class="container mt-4 mb-5">
    <h2 class="mb-4">Student Dashboard</h2>

    <div class="card mb-4 shadow-sm">
      <div class="card-body">
        <div class="row">
          <div class="col-md-8">
            <h4>{{ profile.name }}</h4>
            <p class="text-muted">{{ profile.email }}</p>
            
            <button class="btn btn-outline-primary btn-sm me-2" @click="$router.push('/student/profile/edit')">
              Edit Profile
            </button>

            <label class="btn btn-outline-secondary btn-sm mb-0 me-2">
              Select Resume
              <input type="file" ref="resumeInput" @change="handleFileSelect" accept=".pdf,.doc,.docx" hidden />
            </label>

            <button v-if="selectedFile" class="btn btn-success btn-sm me-2" @click="uploadResume">
              Upload File
            </button>

            <a v-if="profile.resume_url" :href="getResumeLink(profile.resume_url)" class="btn btn-info btn-sm text-white" target="_blank">
              View Resume
            </a>
          </div>
          
          <div class="col-md-4 text-end">
            <p class="mb-1"><strong>CGPA:</strong> {{ profile.cgpa }}</p>
            <p class="mb-1"><strong>Branch:</strong> {{ profile.branch }}</p>
            <p class="mb-0"><strong>Batch:</strong> {{ profile.grad_year }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="card mb-4 shadow-sm">
      <div class="card-body">
        <div class="row g-2">
          <div class="col-md-4">
            <input v-model="filters.search" class="form-control" placeholder="Search company or role...">
          </div>
          <div class="col-md-2">
            <input v-model="filters.branch" class="form-control" placeholder="Branch">
          </div>
          <div class="col-md-2">
            <input v-model="filters.min_cgpa" type="number" class="form-control" placeholder="Min CGPA">
          </div>
          <div class="col-md-2">
            <input v-model="filters.grad_year" type="number" class="form-control" placeholder="Grad Year">
          </div>
          <div class="col-md-2 text-end">
            <button class="btn btn-primary me-2" @click="runFilters">Search</button>
            <button class="btn btn-secondary" @click="clearFilters">Clear</button>
          </div>
        </div>
      </div>
    </div>

    <ul class="nav nav-tabs mb-4">
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'drives' }" @click="activeTab = 'drives'">Available Drives</button>
      </li>
      <li class="nav-item">
        <button class="nav-link fw-semibold" :class="{ active: activeTab === 'applications' }" @click="activeTab = 'applications'">My Applications</button>
      </li>
    </ul>

    <div class="bg-white p-4 border border-top-0 rounded-bottom shadow-sm">
      
      <div v-if="activeTab === 'drives'">
        <div v-if="filteredDrives.length === 0" class="p-3 text-muted">
          No drives found.
        </div>
        
        <table v-else class="table table-striped mb-0">
          <thead>
            <tr>
              <th>Company</th>
              <th>Role</th>
              <th>Criteria</th>
              <th>Deadline</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in filteredDrives" :key="drive.id">
              <td><strong>{{ drive.company_name }}</strong></td>
              <td>{{ drive.title }}</td>
              <td>
                Branch: {{ drive.branch || 'Any' }} <br>
                CGPA: {{ drive.min_cgpa || 'None' }} <br>
                Batch: {{ drive.grad_year || 'Any' }}
              </td>
              <td>{{ formatDate(drive.deadline) }}</td>
              <td>
                <button v-if="hasAlreadyApplied(drive.id)" class="btn btn-secondary btn-sm" disabled>
                  Applied
                </button>
                <button v-else-if="isDeadlinePassed(drive.deadline)" class="btn btn-danger btn-sm" disabled>
                  Closed
                </button>
                <button v-else-if="!checkEligibility(drive)" class="btn btn-warning btn-sm" disabled>
                  Not Eligible
                </button>
                <button v-else class="btn btn-success btn-sm" @click="applyForDrive(drive.id)">
                  Apply Now
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="activeTab === 'applications'">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h5 class="mb-0">Application History</h5>
          <div>
            <button class="btn btn-outline-dark btn-sm me-2" @click="downloadCSV">Download CSV</button>
            <button class="btn btn-primary btn-sm" @click="exportToMail">Get on Mail</button>
          </div>
        </div>

        <div v-if="myApplications.length === 0" class="p-3 text-muted">
          No applications yet.
        </div>
        
        <table v-else class="table table-bordered mb-0">
          <thead>
            <tr>
              <th>Role</th>
              <th>Company</th>
              <th>Date Applied</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in myApplications" :key="app.application_id">
              <td>{{ app.drive_title }}</td>
              <td>{{ app.company_name }}</td>
              <td>{{ formatDate(app.applied_at) }}</td>
              <td>
                <span v-if="app.status === 'applied'" class="badge bg-secondary">Pending</span>
                <span v-if="app.status === 'shortlisted'" class="badge bg-primary">Shortlisted</span>
                <span v-if="app.status === 'selected'" class="badge bg-success">Selected</span>
                <span v-if="app.status === 'rejected'" class="badge bg-danger">Rejected</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

    </div>

  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "StudentDashboard",
  data() {
    return {
      activeTab: 'drives',
      profile: {},
      allDrives: [], 
      filteredDrives: [],
      myApplications: [],
      selectedFile: null,
      filters: {
        search: "",
        branch: "",
        min_cgpa: "",
        grad_year: ""
      }
    };
  },

  mounted() {
    this.fetchProfile();
    this.fetchDrives();
    this.fetchApplications();
  },

  methods: {
    getResumeLink(url) {
      if (!url) {
        return '#';
      }
      let filename = url.split('/').pop();
      let backendBaseUrl = 'http://localhost:5000'; 
      return `${backendBaseUrl}/api/student/resume/${filename}`;
    },

    formatDate(dateString) {
      if (!dateString) {
        return "No Deadline";
      }
      let dateObj = new Date(dateString);
      return dateObj.toLocaleDateString();
    },

    async fetchProfile() {
      try {
        let response = await axios.get("/api/student/profile");
        this.profile = response.data;
      } catch (error) {
        console.error("Error loading profile", error);
      }
    },

    async fetchDrives() {
      try {
        let response = await axios.get("/api/student/drives");
        this.allDrives = response.data;
        this.filteredDrives = this.allDrives;
      } catch (error) {
        console.error("Error loading drives", error);
      }
    },

    async fetchApplications() {
      try {
        let response = await axios.get("/api/student/applications");
        this.myApplications = response.data;
      } catch (error) {
        console.error("Error loading applications", error);
      }
    },

    checkEligibility(drive) {
      if (drive.branch && this.profile.branch) {
        let allowed = drive.branch.toLowerCase().split(',');
        let myBranch = this.profile.branch.toLowerCase();
        if (!allowed.includes(myBranch.trim())) {
          return false;
        }
      }

      if (drive.min_cgpa && this.profile.cgpa) {
        if (Number(this.profile.cgpa) < Number(drive.min_cgpa)) {
          return false;
        }
      }

      if (drive.grad_year && this.profile.grad_year) {
        if (Number(this.profile.grad_year) !== Number(drive.grad_year)) {
          return false;
        }
      }

      return true;
    },

    isDeadlinePassed(deadline) {
      if (!deadline) {
        return false;
      }
      let today = new Date();
      let deadlineDate = new Date(deadline);
      return today > deadlineDate;
    },

    hasAlreadyApplied(driveId) {
      for (let i = 0; i < this.myApplications.length; i++) {
        if (this.myApplications[i].drive_id === driveId) {
          return true;
        }
      }
      return false;
    },

    async applyForDrive(driveId) {
      try {
        await axios.post(`/api/student/drives/${driveId}/apply`);
        alert("Applied successfully!");
        this.fetchApplications();
        this.fetchDrives();
      } catch (error) {
        console.error(error);
        alert("Failed to apply.");
      }
    },

    runFilters() {
      this.filteredDrives = this.allDrives.filter(drive => {
        
        if (this.filters.search) {
          let s = this.filters.search.toLowerCase();
          let title = drive.title.toLowerCase();
          let company = drive.company_name.toLowerCase();
          if (!title.includes(s) && !company.includes(s)) {
            return false;
          }
        }

        if (this.filters.branch) {
          let b = this.filters.branch.toLowerCase();
          if (!drive.branch || !drive.branch.toLowerCase().includes(b)) {
            return false;
          }
        }

        if (this.filters.min_cgpa) {
          if (drive.min_cgpa && Number(drive.min_cgpa) > Number(this.filters.min_cgpa)) {
            return false;
          }
        }

        if (this.filters.grad_year) {
          if (drive.grad_year && Number(drive.grad_year) !== Number(this.filters.grad_year)) {
            return false;
          }
        }

        return true;
      });
    },

    clearFilters() {
      this.filters = {
        search: "",
        branch: "",
        min_cgpa: "",
        grad_year: ""
      };
      this.filteredDrives = this.allDrives;
    },

    handleFileSelect(event) {
      this.selectedFile = event.target.files[0];
    },

    async uploadResume() {
      if (!this.selectedFile) {
        alert("Select a file first.");
        return;
      }

      try {
        let formData = new FormData();
        formData.append("resume", this.selectedFile);

        await axios.post("/api/student/upload_resume", formData, {
          headers: { "Content-Type": "multipart/form-data" }
        });

        alert("Resume uploaded!");
        this.fetchProfile(); 
        this.selectedFile = null;
        this.$refs.resumeInput.value = ""; 

      } catch (error) {
        console.error(error);
        alert("Upload failed.");
      }
    },

    async downloadCSV() {
      try {
        let response = await axios.get("/api/student/applications/download", { responseType: "blob" });
        
        let fileUrl = window.URL.createObjectURL(new Blob([response.data]));
        let link = document.createElement("a");
        link.href = fileUrl;
        link.download = "my_applications.csv";
        link.click();
        
      } catch (error) {
        console.error(error);
        alert("Download failed.");
      }
    },

    async exportToMail() {
      try {
        let response = await axios.get("/api/student/applications/export");
        alert(response.data.msg || "Export started! Check your email shortly.");
      } catch (error) {
        console.error(error);
        alert("Failed to trigger email export.");
      }
    }
  }
};
</script>
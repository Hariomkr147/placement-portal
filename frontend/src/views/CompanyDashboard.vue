<template>
  <div class="container mt-4 mb-5">
    <h2 class="mb-4 text-primary">Company Dashboard</h2>

    <div class="card shadow-sm mb-4">
      <div class="card-body d-flex justify-content-between align-items-center">
        <div>
          <h4 class="mb-1">{{ profile.name || 'Loading...' }}</h4>
          <p class="text-muted mb-2">Company Profile</p>
          <button class="btn btn-outline-primary btn-sm" @click="$router.push('/company/profile/edit')">
            Edit Profile
          </button>
        </div>
        
        <div class="text-end">
          <span v-if="profile.approved" class="badge bg-success fs-6">Approved</span>
          <span v-else-if="profile.rejected" class="badge bg-danger fs-6">Rejected</span>
          <span v-else class="badge bg-warning text-dark fs-6">Pending Approval</span>
        </div>
      </div>
    </div>

    <h4 class="mb-3">Create Placement Drive</h4>
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        
        <div v-if="!profile.approved" class="alert alert-warning">
          Your company profile must be approved by the admin before you can create placement drives.
        </div>

        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label text-muted small mb-0">Job Title</label>
            <input v-model="form.title" class="form-control" placeholder="e.g. Software Engineer" :disabled="!profile.approved">
          </div>
          
          <div class="col-md-6">
            <label class="form-label text-muted small mb-0">Eligible Branch</label>
            <input v-model="form.branch" class="form-control" placeholder="e.g. CSE, IT" :disabled="!profile.approved">
          </div>
          
          <div class="col-md-4">
            <label class="form-label text-muted small mb-0">Minimum CGPA</label>
            <input v-model.number="form.min_cgpa" type="number" class="form-control" placeholder="e.g. 7.5" :disabled="!profile.approved">
          </div>
          
          <div class="col-md-4">
            <label class="form-label text-muted small mb-0">Graduation Year</label>
            <input v-model.number="form.grad_year" type="number" class="form-control" placeholder="e.g. 2024" :disabled="!profile.approved">
          </div>

          <div class="col-md-4">
            <label class="form-label text-muted small mb-0">Application Deadline</label>
            <input v-model="form.deadline" type="datetime-local" class="form-control" :disabled="!profile.approved">
          </div>
          
          <div class="col-12">
            <label class="form-label text-muted small mb-0">Job Description</label>
            <textarea v-model="form.description" class="form-control" rows="3" placeholder="Describe the role and requirements..." :disabled="!profile.approved"></textarea>
          </div>
          
          <div class="col-12 text-end mt-3">
            <button class="btn btn-success px-4" :disabled="!profile.approved" @click="createDrive">
              Create Drive
            </button>
          </div>
        </div>

      </div>
    </div>

    <h4 class="mb-3">My Placement Drives</h4>
    <div class="card shadow-sm mb-4">
      <div class="card-body p-0">
        <div v-if="drives.length === 0" class="p-4 text-center text-muted">
          You haven't posted any drives yet.
        </div>
        
        <table v-else class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Job Title</th>
              <th>Status</th>
              <th>Total Applicants</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in drives" :key="drive.id">
              <td>{{ drive.id }}</td>
              <td class="fw-bold">{{ drive.title }}</td>
              <td>
                <span v-if="drive.status === 'approved'" class="badge bg-success">Approved</span>
                <span v-else-if="drive.status === 'rejected'" class="badge bg-danger">Rejected</span>
                <span v-else class="badge bg-warning text-dark">Pending</span>
              </td>
              <td>
                <span class="badge bg-secondary rounded-pill px-3">{{ drive.applicants || 0 }}</span>
              </td>
              <td>
                <button class="btn btn-primary btn-sm me-2" @click="viewApplicants(drive)">
                  View Applicants
                </button>
                <button v-if="drive.applicants === 0" class="btn btn-outline-dark btn-sm" @click="$router.push(`/company/drive/edit/${drive.id}`)">
                  Edit
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="selectedDrive" class="card shadow-sm mt-5 border-primary">
      <div class="card-header bg-primary text-white d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Applicants for: {{ selectedDrive.title }}</h5>
        <button class="btn btn-sm btn-light text-primary fw-bold" @click="selectedDrive = null">Close</button>
      </div>
      
      <div class="card-body p-0">
        <div v-if="applicants.length === 0" class="p-4 text-center text-muted">
          No students have applied for this drive yet.
        </div>

        <table v-else class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>College</th>
              <th>Batch</th>
              <th>Resume</th>
              <th>Status</th>
              <th>Update Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="app in applicants" :key="app.application_id">
              <td class="fw-semibold">{{ app.student_name }}</td>
              <td>{{ app.student_email }}</td>
              <td>{{ app.college || 'N/A' }}</td>
              <td>{{ app.grad_year || 'N/A' }}</td>
              <td>
                <a v-if="app.resume_url" :href="getResumeLink(app.resume_url)" target="_blank" class="btn btn-sm btn-info text-white">
                  View Resume
                </a>
                <span v-else class="text-muted small">Not provided</span>
              </td>
              <td>
                <span v-if="app.status === 'applied'" class="badge bg-secondary">Applied</span>
                <span v-if="app.status === 'shortlisted'" class="badge bg-warning text-dark">Shortlisted</span>
                <span v-if="app.status === 'selected'" class="badge bg-success">Selected</span>
                <span v-if="app.status === 'rejected'" class="badge bg-danger">Rejected</span>
              </td>
              <td>
                <div class="d-flex gap-1">
                  <button class="btn btn-outline-warning btn-sm text-dark" @click="updateStudentStatus(app.application_id, 'shortlisted')">
                    Shortlist
                  </button>
                  <button class="btn btn-outline-success btn-sm" @click="updateStudentStatus(app.application_id, 'selected')">
                    Select
                  </button>
                  <button class="btn btn-outline-danger btn-sm" @click="updateStudentStatus(app.application_id, 'rejected')">
                    Reject
                  </button>
                </div>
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
  name: "CompanyDashboard",
  data() {
    return {
      profile: {},
      drives: [],
      applicants: [],
      selectedDrive: null,
      
      form: {
        title: "",
        description: "",
        branch: "",
        min_cgpa: null,
        grad_year: null,
        deadline: ""
      }
    };
  },

  mounted() {
    this.fetchProfile();
    this.fetchDrives();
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

    async fetchProfile() {
      try {
        let response = await axios.get("/api/company/profile");
        this.profile = response.data;
      } catch (error) {
        console.error("Failed to load profile", error);
      }
    },

    async fetchDrives() {
      try {
        let response = await axios.get("/api/company/drives");
        this.drives = response.data;
      } catch (error) {
        console.error("Failed to load drives", error);
      }
    },

    async createDrive() {
      if (!this.form.title || !this.form.deadline) {
        alert("Title and Deadline are required.");
        return;
      }

      try {
        await axios.post("/api/company/drives", {
          title: this.form.title,
          description: this.form.description,
          branch: this.form.branch,
          min_cgpa: this.form.min_cgpa,
          grad_year: this.form.grad_year,
          deadline: new Date(this.form.deadline).toISOString()
        });

        alert("Drive created successfully!");
        
        this.form = {
          title: "",
          description: "",
          branch: "",
          min_cgpa: null,
          grad_year: null,
          deadline: ""
        };

        this.fetchDrives();
        
      } catch (error) {
        console.error(error);
        alert("Failed to create drive. Please try again.");
      }
    },

    async viewApplicants(drive) {
      this.selectedDrive = drive;
      try {
        let response = await axios.get(`/api/company/drives/${drive.id}/applicants`);
        this.applicants = response.data;
      } catch (error) {
        console.error("Failed to load applicants", error);
      }
    },

    async updateStudentStatus(appId, newStatus) {
      try {
        await axios.put(`/api/company/application/${appId}/status`, {
          status: newStatus
        });
        
        this.viewApplicants(this.selectedDrive);
      } catch (error) {
        console.error("Failed to update status", error);
        alert("Could not update student status.");
      }
    }
  }
};
</script>
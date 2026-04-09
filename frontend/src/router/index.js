import { createRouter, createWebHistory } from "vue-router"
import auth from "../store/auth"

import HomeView from "../views/HomeView.vue"
import LoginView from "../views/LoginView.vue"
import RegisterView from "../views/RegisterView.vue"
import StudentDashboard from "../views/StudentDashboard.vue"
import CompanyDashboard from "../views/CompanyDashboard.vue"
import AdminDashboard from "../views/AdminDashboard.vue"
import EditCompanyProfile from "../views/EditCompanyProfile.vue"
import EditDrive from "../views/EditDrive.vue"
import StudentProfileEdit from "../views/StudentProfileEdit.vue"

const routes = [
  { path:"/", component:HomeView },
  { path:"/login", component:LoginView },
  { path:"/register", component:RegisterView },
  { path:"/student", component:StudentDashboard, meta:{role:"student"} },
  { path:"/company", component:CompanyDashboard, meta:{role:"company"} },
  { path:"/admin", component:AdminDashboard, meta:{role:"admin"} },
  { path:'/company/profile/edit',component:EditCompanyProfile, meta:{role:"company"}},
  { path:'/company/drive/edit/:id',component:EditDrive, meta:{role:"company"}},
  { path:'/student/profile/edit',component:StudentProfileEdit}
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 1. NAVIGATION GUARD: Handles Authentication & Redirects
router.beforeEach((to, from, next) => {
  const role = auth.getRole()

  // if logged in and tries to access login/register page
  if ((to.path === "/login" || to.path === "/register") && role) {
    if (role === "admin") return next("/admin")
    if (role === "company") return next("/company")
    if (role === "student") return next("/student")
  }

  // protected routes
  if (to.meta.role && to.meta.role !== role) {
    return next("/login")
  }

  next()
})

// 2. DOM CLEANUP: Runs AFTER every route change to fix the black screen bug
router.afterEach(() => {
  // Find all lingering modal backdrops and delete them
  const backdrops = document.querySelectorAll('.modal-backdrop');
  backdrops.forEach(backdrop => backdrop.remove());
  
  // Remove the classes that Bootstrap adds to freeze the page
  document.body.classList.remove('modal-open');
  document.body.style.overflow = '';
  document.body.style.paddingRight = '';
})

export default router
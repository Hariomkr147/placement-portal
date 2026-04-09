<template>

<div class="container mt-4">

<h3>Edit Student Profile</h3>

<div class="card mt-3">

<div class="card-body">

<div class="row g-3">

<div class="col-md-6">
<label>Name</label>
<input v-model="form.name" class="form-control">
</div>

<div class="col-md-6">
<label>Email (cannot change)</label>
<input :value="form.email" class="form-control" disabled>
</div>

<div class="col-md-6">
<label>Branch</label>
<input v-model="form.branch" class="form-control" placeholder="CSE / ECE / ME">
</div>

<div class="col-md-6">
<label>CGPA</label>
<input v-model.number="form.cgpa" type="number" step="0.01" class="form-control">
</div>

<div class="col-md-6">
<label>Graduation Year</label>
<input v-model.number="form.grad_year" type="number" class="form-control">
</div>

<div class="col-md-6">
<label>College</label>
<input v-model="form.college" class="form-control">
</div>

<div class="col-md-6">
<label>Experience Years</label>
<input v-model.number="form.experience_years" type="number" class="form-control">
</div>

</div>

<div class="mt-4">

<button class="btn btn-success me-2" @click="save">
Save Changes
</button>

<button class="btn btn-secondary" @click="cancel">
Cancel
</button>

</div>

</div>

</div>

</div>

</template>


<script>

import axios from "axios"

export default{

data(){

return{

form:{
name:"",
email:"",
branch:"",
cgpa:null,
grad_year:null,
college:"",
experience_years:null
}

}

},

mounted(){

this.loadProfile()

},

methods:{


async loadProfile(){

const res = await axios.get("/api/student/profile")

this.form = res.data

},


async save(){

try{

await axios.put("/api/student/profile",{

name:this.form.name,
branch:this.form.branch,
cgpa:this.form.cgpa,
grad_year:this.form.grad_year,
college:this.form.college,
experience_years:this.form.experience_years

})

alert("Profile updated successfully")

this.$router.push("/student")

}catch(e){

alert(e.response?.data?.msg || "Error updating profile")

}

},


cancel(){

this.$router.push("/student")

}

}

}

</script>
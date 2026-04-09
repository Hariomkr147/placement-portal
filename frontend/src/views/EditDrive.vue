<template>

<div class="container mt-4">

<h3>Edit Placement Drive</h3>

<div class="card">
<div class="card-body">

<div class="row">

<div class="col-md-6">
<label>Title</label>
<input v-model="form.title" class="form-control">
</div>

<div class="col-md-6">
<label>Branch</label>
<input v-model="form.branch" class="form-control">
</div>

<div class="col-md-6 mt-3">
<label>Min CGPA</label>
<input v-model.number="form.min_cgpa" class="form-control">
</div>

<div class="col-md-6 mt-3">
<label>Graduation Year</label>
<input v-model.number="form.grad_year" class="form-control">
</div>

<div class="col-md-12 mt-3">
<label>Description</label>
<textarea v-model="form.description" class="form-control"></textarea>
</div>

<div class="col-md-6 mt-3">
<label>Deadline</label>
<input type="datetime-local"
v-model="form.deadline"
class="form-control">
</div>

</div>

<div class="mt-4">

<button class="btn btn-success" @click="save">
Update Drive
</button>

<button
class="btn btn-secondary ms-2"
@click="$router.push('/company')">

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

form:{}

}

},

mounted(){

this.load()

},

methods:{

async load(){

const id=this.$route.params.id

const res=await axios.get("/api/company/drives")

this.form=res.data.find(d=>d.id==id)

},

async save(){

await axios.put(`/api/company/drives/${this.form.id}`,this.form)

alert("Drive updated")

this.$router.push("/company")

}

}

}

</script>
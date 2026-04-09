<template>

<div class="container mt-4">

<h3>Edit Company Profile</h3>

<div class="card">
<div class="card-body">

<div class="row">

<div class="col-md-6">
<label>Name</label>
<input v-model="form.name" class="form-control">
</div>

<div class="col-md-6">
<label>Website</label>
<input v-model="form.website" class="form-control">
</div>

<div class="col-md-6 mt-3">
<label>HR Contact</label>
<input v-model="form.hr_contact" class="form-control">
</div>

</div>

<div class="mt-4">

<button class="btn btn-success" @click="save">
Save Changes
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

const res=await axios.get("/api/company/profile")

this.form=res.data

},

async save(){

await axios.put("/api/company/profile",this.form)

alert("Profile updated")

this.$router.push("/company")

}

}

}

</script>
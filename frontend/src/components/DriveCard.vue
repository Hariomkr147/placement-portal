<template>
  <div class="card mb-3">
    <div class="card-body">
      <h5 class="card-title">{{ drive.title }}</h5>
      <h6 class="card-subtitle mb-2 text-muted">Company: {{ drive.company_name || drive.company_id }}</h6>
      <p class="card-text">{{ drive.description }}</p>
      <p class="small text-muted">Deadline: {{ formattedDeadline }}</p>
      <button v-if="canApply" @click="$emit('apply', drive.id)" class="btn btn-primary btn-sm">Apply</button>
    </div>
  </div>
</template>

<script>
export default {
  props: ['drive','canApply'],
  computed: {
    formattedDeadline(){
      return this.drive.deadline ? new Date(this.drive.deadline).toLocaleString() : 'N/A'
    }
  }
}
</script>
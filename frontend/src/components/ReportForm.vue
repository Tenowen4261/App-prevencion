<!-- frontend/src/components/ReportForm.vue -->
<template>
  <div>
    <h2>Reportar situación de riesgo</h2>
    <form @submit.prevent="enviarReporte">
      <input v-model="titulo" placeholder="Título" />
      <textarea v-model="descripcion" placeholder="Descripción"></textarea>
      <button type="submit">Enviar</button>
    </form>
  </div>
</template>

<script>
export default {
  data() {
    return {
      titulo: '',
      descripcion: '',
    };
  },
  methods: {
    async enviarReporte() {
      const respuesta = await fetch('http://localhost:8000/reportes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          titulo: this.titulo,
          descripcion: this.descripcion,
        }),
      });
      const data = await respuesta.json();
      alert('Reporte enviado');
    },
  },
};
</script>

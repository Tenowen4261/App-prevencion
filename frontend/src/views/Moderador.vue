<template>
  <div class="moderador-container">
    <h2>🛡️ Panel de Moderador</h2>
    <p class="subtitle">Revisa y actualiza el estado de los reportes enviados por los usuarios.</p>

    <div v-if="error" class="error-box">{{ error }}</div>

    <div class="card">
      <h3>📋 Lista de Reportes</h3>
      <table class="reportes-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Usuario</th>
            <th>Descripción</th>
            <th>Estado</th>
            <th>Acción</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="reporte in reportes" :key="reporte.id">
            <td>{{ reporte.id }}</td>
            <td>{{ reporte.usuario_id }}</td>
            <td>{{ reporte.descripcion }}</td>
            <td>
              <span class="estado" :class="reporte.estado || 'pendiente'">
                {{ reporte.estado || 'pendiente' }}
              </span>
            </td>
            <td>
              <button
                class="btn"
                @click="marcarRevisado(reporte.id)"
                :disabled="reporte.estado === 'revisado'"
              >
                ✔ Marcar Revisado
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Moderador",
  data() {
    return {
      reportes: [],
      error: "",
    };
  },
  async mounted() {
    try {
      const token = localStorage.getItem("token");
      const response = await axios.get("http://localhost:8000/reportes/", {
        headers: { Authorization: `Bearer ${token}` },
      });
      this.reportes = response.data;
    } catch (err) {
      this.error = "Error cargando reportes.";
      console.error(err);
    }
  },
  methods: {
    async marcarRevisado(id) {
      try {
        const token = localStorage.getItem("token");
        await axios.patch(
          `http://localhost:8000/reportes/${id}`,
          { estado: "revisado" },
          { headers: { Authorization: `Bearer ${token}` } }
        );
        this.reportes = this.reportes.map((r) =>
          r.id === id ? { ...r, estado: "revisado" } : r
        );
      } catch (err) {
        this.error = "No se pudo actualizar el reporte.";
        console.error(err);
      }
    },
  },
};
</script>

<style scoped>
.moderador-container {
  padding: 30px;
  font-family: "Segoe UI", Roboto, Arial, sans-serif;
}
.subtitle {
  color: #666;
  margin-bottom: 20px;
}
.card {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
}
.reportes-table {
  width: 100%;
  border-collapse: collapse;
}
.reportes-table th, .reportes-table td {
  border: 1px solid #ddd;
  padding: 10px;
  text-align: left;
}
.reportes-table th {
  background: #1A5B93;
  color: white;
}
.estado {
  padding: 4px 8px;
  border-radius: 6px;
  font-weight: bold;
  text-transform: capitalize;
  color: white;
}
.estado.pendiente { background: #f39c12; }
.estado.revisado { background: #2ecc71; }
.btn {
  background: #1A5B93;
  color: white;
  padding: 8px 12px;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.3s ease;
}
.btn:disabled {
  background: #aaa;
  cursor: not-allowed;
}
.btn:hover:not(:disabled) {
  background: #164b78;
}
.error-box {
  background: #eb5757;
  color: white;
  padding: 10px;
  border-radius: 6px;
  margin-bottom: 15px;
  font-weight: bold;
}
</style>

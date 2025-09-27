<template>
  <div class="admin-container">
    <h2>⚙️ Panel de Administración</h2>
    <p class="subtitle">Gestiona usuarios y envía alertas a la comunidad.</p>

    <div v-if="error" class="error-box">{{ error }}</div>

    <div class="admin-grid">
      <!-- Usuarios -->
      <div class="card">
        <h3>👥 Usuarios Registrados</h3>
        <table class="usuarios-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Nombre</th>
              <th>Correo</th>
              <th>Rol</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="usuario in usuarios" :key="usuario.id">
              <td>{{ usuario.id }}</td>
              <td>{{ usuario.nombre }}</td>
              <td>{{ usuario.correo }}</td>
              <td><span class="tag" :class="usuario.rol">{{ usuario.rol }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Emitir Alerta -->
      <div class="card">
        <h3>🚨 Emitir Alerta</h3>
        <form @submit.prevent="emitirAlerta" class="alert-form">
          <textarea v-model="alerta" placeholder="Escribe la alerta..." required></textarea>
          <button type="submit" class="btn">Enviar Alerta</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Admin",
  data() {
    return {
      usuarios: [],
      alerta: "",
      error: "",
    };
  },
  async mounted() {
    try {
      const token = localStorage.getItem("token");
      const response = await axios.get("http://localhost:8000/usuarios", {
        headers: { Authorization: `Bearer ${token}` },
      });
      this.usuarios = response.data;
    } catch (err) {
      this.error = "Error cargando usuarios.";
      console.error(err);
    }
  },
  methods: {
    async emitirAlerta() {
      try {
        const token = localStorage.getItem("token");
        await axios.post(
          "http://localhost:8000/emitir-alerta",
          { mensaje: this.alerta },
          { headers: { Authorization: `Bearer ${token}` } }
        );
        alert("✅ Alerta enviada");
        this.alerta = "";
      } catch (err) {
        this.error = "Error emitiendo alerta.";
        console.error(err);
      }
    },
  },
};
</script>

<style scoped>
.admin-container {
  padding: 30px;
  font-family: "Segoe UI", Roboto, Arial, sans-serif;
}
.subtitle {
  color: #666;
  margin-bottom: 20px;
}
.admin-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 20px;
}
.card {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
}
.usuarios-table {
  width: 100%;
  border-collapse: collapse;
}
.usuarios-table th, .usuarios-table td {
  border: 1px solid #ddd;
  padding: 10px;
  text-align: left;
}
.usuarios-table th {
  background: #1A5B93;
  color: white;
}
.tag {
  padding: 4px 8px;
  border-radius: 6px;
  font-weight: bold;
  text-transform: capitalize;
  color: white;
}
.tag.admin { background: #e74c3c; }
.tag.moderador { background: #f39c12; }
.tag.usuario { background: #2ecc71; }
.alert-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.alert-form textarea {
  resize: none;
  min-height: 80px;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
}
.btn {
  background: #1A5B93;
  color: white;
  padding: 10px;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.3s ease;
}
.btn:hover {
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

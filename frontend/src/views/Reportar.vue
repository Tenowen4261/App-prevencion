<template>
  <div class="reportar-container">
    <div class="card">
      <h2>📋 Reportar Situación</h2>
      <p class="subtitle">Completa el formulario para registrar un nuevo reporte.</p>

      <div v-if="mensaje" :class="['alert', { error: isError }]">
        {{ mensaje }}
      </div>

      <form @submit.prevent="enviarReporte">
        <!-- Tipo -->
        <div class="form-group">
          <label for="tipo">Tipo de situación</label>
          <select v-model="formulario.tipo" id="tipo" required>
            <option disabled value="">Seleccione un tipo</option>
            <optgroup label="Riesgos Urbanos">
              <option>Robo</option>
              <option>Accidente automovilístico</option>
              <option>Protesta</option>
              <option>Violencia / Riña</option>
            </optgroup>
            <optgroup label="Desastres Naturales">
              <option>Inundación</option>
              <option>Sismo / Temblor</option>
              <option>Deslizamiento de tierra</option>
              <option>Granizada</option>
              <option>Tormenta eléctrica</option>
            </optgroup>
            <optgroup label="Emergencias">
              <option>Incendio</option>
              <option>Fuga de gas</option>
              <option>Colapso de estructura</option>
            </optgroup>
            <option>Otro</option>
          </select>
        </div>

        <!-- Descripción -->
        <div class="form-group">
          <label for="descripcion">Descripción</label>
          <textarea
            v-model="formulario.descripcion"
            id="descripcion"
            rows="3"
            placeholder="Describe lo ocurrido..."
            required
          ></textarea>
        </div>

        <!-- Foto -->
        <div class="form-group">
          <label for="foto">Foto (opcional)</label>
          <input type="file" id="foto" @change="cargarImagen" />
        </div>

        <button type="submit" class="btn primary">🚀 Enviar Reporte</button>
      </form>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "Reportar",
  data() {
    return {
      formulario: {
        tipo: "",
        descripcion: "",
        imagen: null,
      },
      mensaje: "",
      isError: false,
    };
  },
  methods: {
    cargarImagen(e) {
      this.formulario.imagen = e.target.files[0];
    },
    async enviarReporte() {
      try {
        const token = localStorage.getItem("token");
        const userId = localStorage.getItem("user_id");

        if (!token) {
          this.mostrarMensaje("Debes iniciar sesión antes de reportar.", true);
          return;
        }

        const formData = new FormData();
        formData.append("usuario_id", userId);
        formData.append("tipo", this.formulario.tipo);
        formData.append("descripcion", this.formulario.descripcion);
        if (this.formulario.imagen) {
          formData.append("foto", this.formulario.imagen);
        }

        await axios.post("http://localhost:8000/reportes/", formData, {
          headers: {
            "Content-Type": "multipart/form-data",
            Authorization: `Bearer ${token}`,
          },
        });

        this.mostrarMensaje("✅ Reporte enviado con éxito.");
        this.formulario = { tipo: "", descripcion: "", imagen: null };
      } catch (err) {
        console.error("Error al enviar reporte:", err.response || err);
        this.mostrarMensaje("❌ Error enviando el reporte. Intenta de nuevo.", true);
      }
    },
    mostrarMensaje(texto, error = false) {
      this.mensaje = texto;
      this.isError = error;
      setTimeout(() => {
        this.mensaje = "";
        this.isError = false;
      }, 3000);
    },
  },
};
</script>

<style scoped>
.reportar-container {
  display: flex;
  justify-content: center;
  padding: 40px 20px;
}
.card {
  background: #fff;
  padding: 25px;
  border-radius: 12px;
  max-width: 500px;
  width: 100%;
  box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
}
h2 {
  margin-bottom: 10px;
  color: #1A5B93;
}
.subtitle {
  margin-bottom: 20px;
  color: #666;
}
.form-group {
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
}
label {
  font-weight: bold;
  margin-bottom: 6px;
}
input, select, textarea {
  padding: 10px;
  border-radius: 6px;
  border: 1px solid #ccc;
  font-size: 14px;
}
textarea {
  resize: none;
}
.btn.primary {
  background: #1A5B93;
  color: white;
  padding: 12px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  width: 100%;
  transition: background 0.3s;
}
.btn.primary:hover {
  background: #164b78;
}
.alert {
  margin-bottom: 15px;
  padding: 10px;
  border-radius: 6px;
  font-weight: bold;
  text-align: center;
  background: #2ecc71;
  color: white;
}
.alert.error {
  background: #e74c3c;
}
</style>

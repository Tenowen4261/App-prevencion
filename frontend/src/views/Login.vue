<template>
  <div class="login-page">
    <div class="login-card">
      <h2>🔐 Iniciar Sesión</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="correo">Correo electrónico</label>
          <input v-model="correo" type="email" id="correo" required />
        </div>

        <div class="form-group">
          <label for="password">Contraseña</label>
          <input v-model="password" type="password" id="password" required />
        </div>

        <button type="submit" class="btn">Ingresar</button>

        <p v-if="error" class="error-box">{{ error }}</p>
      </form>
    </div>
  </div>
</template>
<script>
import axios from "axios";

export default {
  name: "Login",
  data() {
    return {
      correo: "",
      password: "",
      error: ""
    };
  },
  methods: {
    async handleLogin() {
      try {
        console.log("Payload login:", {
          correo: this.correo,
          contrasena: this.password
        });

        const response = await axios.post("http://127.0.0.1:8000/login", {
          correo: this.correo,
          contrasena: this.password
        });

        const token = response.data.access_token;
        const role = response.data.role;
        const userId = response.data.user_id;

        // Guardar en localStorage
        localStorage.setItem("token", token);
        localStorage.setItem("role", role);
        localStorage.setItem("user_id", userId);

        // Redirigir al Home
        this.$router.push("/");
      } catch (err) {
        this.error = "❌ Credenciales inválidas o error en el servidor.";
        console.error("Error login:", (err.response && err.response.data) ? err.response.data : err.message);
      }
    }
  }
};
</script>
<style scoped>
/* Fondo degradado */
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(135deg, #1A5B93, #5CA08E);
  font-family: "Segoe UI", Roboto, Arial, sans-serif;
}

/* Card centrada */
.login-card {
  background: #fff;
  padding: 30px 40px;
  border-radius: 12px;
  box-shadow: 0px 6px 18px rgba(0,0,0,0.2);
  width: 100%;
  max-width: 380px;
  text-align: center;
}

.login-card h2 {
  margin-bottom: 20px;
  color: #1A5B93;
}

/* Inputs */
.form-group {
  margin-bottom: 15px;
  text-align: left;
}

.form-group label {
  font-size: 14px;
  font-weight: 600;
  color: #444;
  margin-bottom: 6px;
  display: block;
}

input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.2s ease;
}

input:focus {
  border-color: #1A5B93;
  outline: none;
  box-shadow: 0 0 5px rgba(26, 91, 147, 0.4);
}

/* Botón */
.btn {
  background: #1A5B93;
  color: #fff;
  padding: 12px;
  border: none;
  border-radius: 6px;
  font-size: 15px;
  font-weight: 600;
  width: 100%;
  cursor: pointer;
  transition: background 0.3s ease;
}

.btn:hover {
  background: #164b78;
}

/* Caja de error */
.error-box {
  margin-top: 15px;
  padding: 10px;
  border-radius: 6px;
  background: #eb5757;
  color: #fff;
  font-weight: 600;
  font-size: 14px;
}
</style>

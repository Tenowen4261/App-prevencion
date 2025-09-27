<!-- frontend/src/components/LoginForm.vue -->
<template>
  <div class="login-form">
    <h2>Iniciar Sesión</h2>
    <form @submit.prevent="onSubmit">
      <div>
        <label>Correo</label>
        <input v-model="correo" type="email" required />
      </div>
      <div>
        <label>Contraseña</label>
        <input v-model="contraseña" type="password" required />
      </div>
      <div>
        <button type="submit">Entrar</button>
      </div>
      <div v-if="error" style="color: red; margin-top: 8px">{{ error }}</div>
    </form>
  </div>
</template>

<script>
import { login } from '../services/api';

export default {
  name: 'LoginForm',
  data() {
    return {
      correo: '',
      contraseña: '',
      error: null,
    };
  },
  methods: {
    async onSubmit() {
      this.error = null;
      try {
        const resp = await login({ correo: this.correo, contraseña: this.contraseña });
        // role stored by login function already
        // redirigir según rol
        const role = resp.role;
        if (role === 'admin') {
          this.$router.push('/admin');
        } else if (role === 'moderador') {
          this.$router.push('/moderador');
        } else {
          this.$router.push('/reportar');
        }
      } catch (err) {
        console.error(err);
        this.error = err.response?.data?.detail || 'Error iniciando sesión';
      }
    },
  },
};
</script>

<style scoped>
.login-form { max-width: 400px; margin: 20px auto; }
.login-form input { width: 100%; padding: 8px; margin-top: 6px; }
.login-form button { margin-top: 10px; padding: 8px 16px; }
</style>

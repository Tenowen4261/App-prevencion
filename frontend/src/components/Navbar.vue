<template>
  <nav>
    <router-link to="/">Inicio</router-link>
    <router-link v-if="isLogged && (role === 'admin')" to="/admin">Admin</router-link>
    <router-link v-if="isLogged && (role === 'admin' || role === 'moderador')" to="/moderador">Moderador</router-link>
    <router-link v-if="isLogged" to="/reportar">Reportar</router-link>
    <a v-if="!isLogged" @click.prevent="$router.push('/login')">Entrar</a>
    <a v-if="isLogged" @click.prevent="salir">Salir</a>
  </nav>
</template>

<script>
export default {
  computed: {
    role() {
      return localStorage.getItem('role');
    },
    isLogged() {
      return !!localStorage.getItem('token');
    }

  },
  methods: {
    salir() {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      this.$router.push('/');
    }
  }
};
</script>

<style scoped>
nav {
  background: #333;
  padding: 10px;
  position: fixed; /* 👈 navbar fijo */
  top: 0;
  left: 0;
  width: 100%;
  z-index: 1000; /* 👈 encima de todo */
}

a, a.router-link-active {
  color: white;
  margin: 0 10px;
  text-decoration: none;
}
</style>

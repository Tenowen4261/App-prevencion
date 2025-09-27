<template>
  <div id="app">
    <Navbar />
    <main class="contenido">
      <router-view />
    </main>
  </div>
</template>

<script>
import Navbar from './components/Navbar.vue';

export default {
  components: { Navbar }
};
</script>

<style>
body {
  margin: 0;
  font-family: Arial, sans-serif;
}

.contenido {
  padding: 20px;
  margin-top: 60px; /* 👈 espacio debajo del navbar */
}
</style>

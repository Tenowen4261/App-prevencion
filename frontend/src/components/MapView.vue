<template>
  <div id="map-view">
    <!-- Botón para mostrar el formulario -->
    <button class="toggle-button" @click="mostrarFormulario = !mostrarFormulario">
      {{ mostrarFormulario ? 'Cerrar' : 'Reportar situación' }}
    </button>

    <!-- Formulario flotante -->
    <div v-if="mostrarFormulario" class="formulario-reporte">
      <h3>Reportar Situación de Riesgo</h3>
      <form @submit.prevent="enviarReporte">
        <label for="tipo">Tipo:</label>
        <select v-model="formulario.tipo" required>
          <option disabled value="">Seleccione un tipo</option>
          <option>Incendios</option>
          <option>Inundaciones</option>
          <option>Terremotos</option>
          <option>Condiciones de las vías</option>
          <option>Accidentes de tráfico</option>
          <option>Protestas</option>
        </select>

        <label for="descripcion">Descripción:</label>
        <textarea v-model="formulario.descripcion" required></textarea>

        <label for="imagen">Foto (opcional):</label>
        <input type="file" @change="cargarImagen" />

        <p><strong>Ubicación:</strong> {{ formulario.latitud }}, {{ formulario.longitud }}</p>

        <button type="submit">Enviar</button>
      </form>
    </div>

    <!-- Mapa -->
    <div id="mapa"></div>
  </div>
</template>

<script>
import L from 'leaflet';
import 'leaflet-control-geocoder';
import 'leaflet/dist/leaflet.css';
import { io } from 'socket.io-client';

export default {
  name: 'MapView',
  data() {
    return {
      mostrarFormulario: false,
      mapa: null,
      marcador: null,
      formulario: {
        tipo: '',
        descripcion: '',
        imagen: null,
        latitud: null,
        longitud: null,
      },
      socket: null
    };
  },
  methods: {
    initMapa() {
      this.mapa = L.map('mapa', {
        center: [4.711, -74.0721],
        zoom: 12,
        maxZoom: 18,
        minZoom: 10,
        maxBounds: [[-90, -180], [90, 180]],
      });

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
      }).addTo(this.mapa);

      const geocoder = L.Control.geocoder({
        defaultMarkGeocode: false
      })
      .on('markgeocode', (e) => {
        const center = e.geocode.center;
        this.mapa.setView(center, 16);
        this.agregarMarcador(center.lat, center.lng);
      })
      .addTo(this.mapa);

      const gpsButton = L.control({ position: 'topleft' });
      gpsButton.onAdd = () => {
        const div = L.DomUtil.create('div', 'leaflet-bar');
        div.innerHTML = '<a href="#" title="Mi ubicación actual" style="font-size:18px;">📍</a>';
        div.onclick = (e) => {
          e.preventDefault();
          this.obtenerUbicacion();
        };
        return div;
      };
      gpsButton.addTo(this.mapa);

      this.mapa.on('click', (e) => {
        this.agregarMarcador(e.latlng.lat, e.latlng.lng);
      });
    },

    agregarMarcador(lat, lng) {
      if (this.marcador) this.marcador.remove();

      this.marcador = L.marker([lat, lng]).addTo(this.mapa);
      this.formulario.latitud = lat;
      this.formulario.longitud = lng;
    },

    obtenerUbicacion() {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition((position) => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          this.mapa.setView([lat, lng], 16);
          this.agregarMarcador(lat, lng);
        });
      } else {
        alert('Geolocalización no soportada por el navegador.');
      }
    },

    cargarImagen(e) {
      this.formulario.imagen = e.target.files[0];
    },

    enviarReporte() {
      alert('Reporte enviado (simulado)');
    },

    initSocket() {
      this.socket = io('http://localhost:8000', {
        transports: ['websocket'],
        reconnectionAttempts: 5,
        reconnectionDelay: 2000
      });

      this.socket.on('connect', () => {
        console.log('✅ Conectado al servidor WebSocket');
        alert('✅ Conectado al servidor WebSocket');
      });

      this.socket.on('connect_error', (err) => {
        console.error('❌ Error de conexión WebSocket:', err.message);
        alert('❌ Error al conectar con WebSocket: ' + err.message);
      });

      this.socket.on('alerta', (data) => {
        console.log('📢 Alerta recibida:', data);
        alert(`📢 Nueva alerta: ${data.mensaje} - Tipo: ${data.tipo}`);
      });
    }
  },

  mounted() {
    this.initMapa();
    this.initSocket();
  }
};
</script>

<style scoped>
#map-view {
  position: relative;
  height: 100vh;
}

#mapa {
  height: 100%;
  width: 100%;
  z-index: 0;
}

.toggle-button {
  position: absolute;
  top: 80px;
  left: 15px;
  z-index: 1001;
  padding: 10px;
  background-color: #008cba;
  color: white;
  border: none;
  cursor: pointer;
  border-radius: 5px;
}

.formulario-reporte {
  position: absolute;
  top: 140px;
  left: 15px;
  z-index: 1000;
  background: rgba(255, 255, 255, 0.95);
  padding: 20px;
  border-radius: 10px;
  width: 300px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.3);
}

form input,
form select,
form textarea,
form button {
  width: 100%;
  margin-bottom: 10px;
}
</style>

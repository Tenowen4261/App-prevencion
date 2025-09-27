<template>
  <div class="container">
    <div class="map-container" id="map"></div>

    <div class="buttons-group">
      <button class="btn primary" @click="abrirFormulario">
        {{ mostrarFormulario ? 'Ocultar' : '📝 Reportar' }}
      </button>

      <button class="btn secondary" @click="toggleUbicacion">
        📍 Mi ubicación
      </button>

      <button class="btn danger" @click="logout">
        🚪 Cerrar sesión
      </button>
    </div>

    <div v-if="mostrarFormulario" class="formulario-reporte">
      <h3>📋 Reportar Situación</h3>
      <form @submit.prevent="enviarReporte">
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
        <div class="form-group">
          <label for="descripcion">Descripción</label>
          <textarea v-model="formulario.descripcion" id="descripcion" rows="3" placeholder="Describe lo ocurrido..." required></textarea>
        </div>
        <div class="form-group">
          <label for="foto">Foto (opcional)</label>
          <input type="file" id="foto" @change="cargarImagen" />
        </div>
        <button type="submit" class="btn primary full-width">🚀 Enviar reporte</button>
      </form>
    </div>

    <div v-if="message" :class="['message-box', { 'error': isError }]">
      {{ message }}
    </div>

    <div class="filters-legend">
      <h4>🔍 Filtros y leyenda</h4>
      <div class="filters-group">
        <label><input type="checkbox" v-model="filtrosHotspots.alto"><span class="legend-box high"></span> Riesgo Alto</label>
        <label><input type="checkbox" v-model="filtrosHotspots.medio"><span class="legend-box medium"></span> Riesgo Medio</label>
        <label><input type="checkbox" v-model="filtrosHotspots.bajo"><span class="legend-box low"></span> Riesgo Bajo</label>
      </div>
      <div class="filters-group mt-3">
        <label><input type="checkbox" v-model="filtrosReportes.individual"><span class="legend-box individual"></span> Reportes Individuales</label>
      </div>
    </div>

    <!-- 🔹 Chatbot flotante -->
    <button class="chatbot-toggle" @click="mostrarChatbot = !mostrarChatbot">
      💬
    </button>

    <transition name="slide">
      <div v-if="mostrarChatbot" class="chatbot-panel">
        <h4>🤖 Chatbot Asistente</h4>
        <div class="chat-window">
          <div v-for="(msg, index) in mensajesChat" :key="index" class="chat-message" :class="msg.tipo">
            {{ msg.texto }}
          </div>
        </div>
        <div class="chat-input">
          <input type="text" v-model="mensajeUsuario" placeholder="Escribe tu mensaje..." @keyup.enter="enviarMensajeChat" />
          <button @click="enviarMensajeChat">Enviar</button>
        </div>
      </div>
    </transition>
  </div>
</template>
<script>
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import "leaflet-control-geocoder/dist/Control.Geocoder.js";
import { io } from 'socket.io-client';
import axios from 'axios';

export default {
  name: 'Home',
  data() {
    return {
      mapa: null,
      marcador: null,
      marcadorPrecision: null,
      marcadorUbicacionActual: null,
      watchId: null,
      gpsIcon: L.icon({
        iconUrl: '/gps-icon.png',
        iconSize: [32, 32],
        iconAnchor: [16, 32],
      }),
      mostrarFormulario: false,
      formulario: {
        tipo: '',
        descripcion: '',
        imagen: null,
        latitud: null,
        longitud: null,
      },
      socket: null,
      reportes: [],
      marcadoresReportes: [],
      hotspots: [],
      marcadoresHotspots: [],
      filtrosHotspots: {
        alto: true,
        medio: true,
        bajo: true,
      },
      filtrosReportes: {
        individual: true,
      },
      message: "",
      isError: false,
      messageTimeout: null,

      // 🔹 Chatbot
      mostrarChatbot: false,
      mensajesChat: [],
      mensajeUsuario: "",
    };
  },
  watch: {
    filtrosReportes: {
      deep: true,
      handler() {
        this.mostrarReportesIndividuales();
      },
    },
    filtrosHotspots: {
      deep: true,
      handler() {
        this.mostrarHotspots();
      },
    },
  },
  mounted() {
    this.initMapa();
    this.initSocket();
    this.cargarReportesIndividuales();
    this.cargarHotspots();
  },
  methods: {
    showMessage(text, isError = false) {
      this.message = text;
      this.isError = isError;
      if (this.messageTimeout) {
        clearTimeout(this.messageTimeout);
      }
      this.messageTimeout = setTimeout(() => {
        this.message = "";
        this.isError = false;
      }, 3000);
    },

    // 🔹 Logout
    logout() {
      localStorage.clear(); // elimina token, role y user_id
      this.$router.push("/login"); // redirige al login
    },

    // 🔹 Validación para mostrar formulario solo si hay login
    abrirFormulario() {
      const token = localStorage.getItem("token");
      if (!token) {
        this.showMessage("🔑 Debes iniciar sesión para enviar un reporte.", true);
        setTimeout(() => {
          this.$router.push("/login");
        }, 1000);
        return;
      }
      this.mostrarFormulario = !this.mostrarFormulario;
    },

    // 🔹 Inicialización del mapa
    initMapa() {
      if (this.mapa) {
        this.mapa.remove();
      }

      this.mapa = L.map('map', {
        center: [4.6097, -74.0817],
        zoom: 12,
        maxZoom: 18,
        minZoom: 2,
        zoomControl: false,
      });

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        noWrap: true,
      }).addTo(this.mapa);

      L.Control.geocoder().addTo(this.mapa);

      this.mapa.on('click', (e) => {
        this.detenerSeguimiento();
        if (this.marcadorPrecision) {
          this.marcadorPrecision.remove();
          this.marcadorPrecision = null;
        }
        this.agregarMarcador(e.latlng.lat, e.latlng.lng, this.gpsIcon);
      });
    },
    
    // 🔹 Agregar marcador en el mapa
    agregarMarcador(lat, lng, icon = null) {
      if (this.marcador) this.marcador.remove();
      
      if (icon) {
        this.marcador = L.marker([lat, lng], { icon: icon }).addTo(this.mapa);
      } else {
        this.marcador = L.marker([lat, lng]).addTo(this.mapa);
      }

      this.formulario.latitud = lat;
      this.formulario.longitud = lng;
    },

    // 🔹 Encender / apagar ubicación
    toggleUbicacion() {
      if (this.watchId) {
        this.detenerSeguimiento();
      } else {
        this.iniciarSeguimiento();
      }
    },
    // 🔹 Seguimiento GPS
    iniciarSeguimiento() {
      if (!navigator.geolocation) {
        this.showMessage('Geolocalización no soportada por el navegador.', true);
        return;
      }
      if (this.marcadorUbicacionActual) this.marcadorUbicacionActual.remove();
      if (this.marcadorPrecision) this.marcadorPrecision.remove();

      this.watchId = navigator.geolocation.watchPosition(
        (position) => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          const accuracy = position.coords.accuracy;

          this.mapa.setView([lat, lng], 16);

          if (this.marcadorUbicacionActual) {
            this.marcadorUbicacionActual.setLatLng([lat, lng]);
          } else {
            this.marcadorUbicacionActual = L.circleMarker([lat, lng], {
              radius: 8,
              fillColor: '#1A5B93',
              color: '#ffffff',
              weight: 2,
              opacity: 1,
              fillOpacity: 1,
            }).addTo(this.mapa);
          }
          
          if (this.marcadorPrecision) {
            this.marcadorPrecision.setLatLng([lat, lng]).setRadius(accuracy);
          } else {
            this.marcadorPrecision = L.circle([lat, lng], {
              radius: accuracy,
              color: '#1A5B93',
              fillColor: '#1A5B93',
              fillOpacity: 0.15,
              weight: 2,
              opacity: 0.8,
            }).addTo(this.mapa);
          }
        },
        (error) => {
          console.error("Error al obtener la ubicación:", error);
          this.showMessage("No se pudo obtener tu ubicación. Asegúrate de que la geolocalización está habilitada.", true);
          this.detenerSeguimiento();
        },
        { enableHighAccuracy: true, timeout: 5000, maximumAge: 0 }
      );
    },
    detenerSeguimiento() {
      if (this.watchId) {
        navigator.geolocation.clearWatch(this.watchId);
        this.watchId = null;
      }
      if (this.marcadorUbicacionActual) {
        this.marcadorUbicacionActual.remove();
        this.marcadorUbicacionActual = null;
      }
      if (this.marcadorPrecision) {
        this.marcadorPrecision.remove();
        this.marcadorPrecision = null;
      }
    },

    // 🔹 Subir imagen al reporte
    cargarImagen(e) {
      this.formulario.imagen = e.target.files[0];
    },

    // 🔹 Enviar reporte con autenticación
    async enviarReporte() {
      if (!this.formulario.latitud || !this.formulario.longitud) {
        this.showMessage("Por favor, selecciona un punto en el mapa para reportar.", true);
        return;
      }
      if (!this.formulario.tipo) {
        this.showMessage("Por favor, selecciona un tipo de situación.", true);
        return;
      }

      try {
        const userId = localStorage.getItem("user_id");
        const token = localStorage.getItem("token");

        const formData = new FormData();
        formData.append("usuario_id", userId);
        formData.append("descripcion", this.formulario.descripcion);
        formData.append("latitud", this.formulario.latitud);
        formData.append("longitud", this.formulario.longitud);
        formData.append("tipo", this.formulario.tipo);
        if (this.formulario.imagen) {
          formData.append("foto", this.formulario.imagen);
        }

        await axios.post("http://127.0.0.1:8000/reportes/", formData, {
          headers: { 
            "Content-Type": "multipart/form-data",
            "Authorization": `Bearer ${token}`
          },
        });

        this.showMessage("✅ Reporte enviado con éxito.");
        this.formulario = { tipo: '', descripcion: '', imagen: null, latitud: null, longitud: null };
        this.mostrarFormulario = false;
        if (this.marcador) this.marcador.remove();
        this.detenerSeguimiento();
        this.cargarReportesIndividuales();

      } catch (err) {
        console.error("Error al enviar reporte:", err.response || err);
        this.showMessage("❌ Error enviando el reporte. Intenta de nuevo.", true);
      }
    },

    // 🔹 WebSockets
    initSocket() {
      this.socket = io('http://localhost:8000', {
        transports: ['websocket'],
        reconnectionAttempts: 5,
        reconnectionDelay: 2000
      });

      this.socket.on('connect', () => {
        console.log('✅ Conectado al servidor WebSocket');
      });

      this.socket.on('connect_error', (err) => {
        console.error('❌ Error de conexión WebSocket:', err.message);
      });

      this.socket.on('alerta', (data) => {
        console.log('📢 Alerta recibida:', data);
        this.showMessage(`📢 Nueva alerta: ${data.mensaje} - Tipo: ${data.tipo}`);
      });
    },

    // 🔹 Reportes
    async cargarReportesIndividuales() {
      try {
        const res = await axios.get("http://127.0.0.1:8000/reportes/");
        console.log("✅ Reportes individuales recibidos del backend:", res.data);
        this.reportes = res.data;
        this.mostrarReportesIndividuales();
      } catch (error) {
        console.error("❌ Error cargando reportes individuales:", error.message);
      }
    },
    mostrarReportesIndividuales() {
      this.marcadoresReportes.forEach(m => this.mapa.removeLayer(m));
      this.marcadoresReportes = [];

      if (!this.filtrosReportes.individual) return;
      
      this.reportes.forEach(r => {
        const lat = parseFloat(r.latitud);
        const lng = parseFloat(r.longitud);

        if (isNaN(lat) || isNaN(lng)) {
          console.warn("⚠️ Reporte con coordenadas inválidas:", r);
          return;
        }

        const nivel = this.getNivelRiesgo(r.tipo);
        const marker = L.circleMarker([lat, lng], {
          radius: 6,
          fillColor: this.getColor(nivel),
          color: "#000",
          weight: 1,
          opacity: 1,
          fillOpacity: 0.7,
        }).addTo(this.mapa);

        marker.bindPopup(`<b>${r.tipo}</b><br>${r.descripcion}<br><small>${r.fecha}</small>`);
        this.marcadoresReportes.push(marker);
      });
    },

    // 🔹 Hotspots
    async cargarHotspots() {
      try {
        const response = await axios.get('http://127.0.0.1:8000/hotspots/');
        this.hotspots = response.data;
        console.log('🔥 Hotspots recibidos del backend:', this.hotspots);
        this.mostrarHotspots(); 
      } catch (error) {
        console.error('❌ Error cargando hotspots:', error);
      }
    },
    mostrarHotspots() {
      this.marcadoresHotspots.forEach(m => this.mapa.removeLayer(m));
      this.marcadoresHotspots = [];

      const hotspotsFiltrados = this.hotspots.filter(hotspot => {
        let nivel = "bajo";
        if (hotspot.size > 20) nivel = "alto";
        else if (hotspot.size > 10) nivel = "medio";
        return this.filtrosHotspots[nivel];
      });

      hotspotsFiltrados.forEach(hotspot => {
        let nivel = "bajo";
        if (hotspot.size > 20) nivel = "alto";
        else if (hotspot.size > 10) nivel = "medio";
        const scaleFactor = 5.0; 
        const baseRadius = hotspot.radius && hotspot.radius > 0 ? hotspot.radius : 50;
        const circleRadius = baseRadius * scaleFactor;
        
        if (circleRadius) {
          const circle = L.circle([hotspot.latitud, hotspot.longitud], {
            radius: circleRadius,
            color: this.getColor(nivel),
            fillColor: this.getColor(nivel),
            fillOpacity: 0.4,
            weight: 2
          }).addTo(this.mapa);

          circle.bindPopup(`<b>Zona de Riesgo</b><br>Nivel: ${nivel.toUpperCase()}<br>Reportes en la zona: ${hotspot.size}`);
          this.marcadoresHotspots.push(circle);
        }
      });

      if (this.hotspots.length > 0) {
        this.mapa.setView([this.hotspots[0].latitud, this.hotspots[0].longitud], 13);
      }
    },

    // 🔹 Utilidades de riesgo
    getNivelRiesgo(tipo) {
      const alto = ["Sismo / Temblor", "Incendio", "Deslizamiento de tierra", "Colapso de estructura", "Inundación"];
      const medio = ["Accidente automovilístico", "Violencia / Riña", "Robo", "Fuga de gas", "Tormenta eléctrica"];
      if (alto.includes(tipo)) return "alto";
      if (medio.includes(tipo)) return "medio";
      return "bajo";
    },
    getColor(nivel) {
      if (nivel === "alto") return "#EB5757";
      if (nivel === "medio") return "#F2C94C";
      if (nivel === "bajo") return "#75C689";
      return "#5CA08E";
    },

    // 🔹 Chatbot
    async enviarMensajeChat() {
      if (!this.mensajeUsuario.trim()) return;

      this.mensajesChat.push({ texto: this.mensajeUsuario, tipo: "usuario" });

      try {
        const response = await axios.post("http://localhost:5005/webhooks/rest/webhook", {
          sender: "usuario",
          message: this.mensajeUsuario,
        });

        if (response.data && response.data.length > 0) {
          response.data.forEach(msg => {
            this.mensajesChat.push({ texto: msg.text, tipo: "bot" });
          });
        }
      } catch (error) {
        console.error("❌ Error al conectar con el chatbot:", error);
        this.mensajesChat.push({ texto: "⚠️ No se pudo conectar con el chatbot.", tipo: "bot" });
      }

      this.mensajeUsuario = "";
    },
  },
};
</script>
<style scoped>
/* ===========================
   Estilos generales
=========================== */
.container {
  position: relative;
  height: 100vh;
  width: 100%;
  font-family: Arial, sans-serif;
  overflow: hidden;
}
.map-container {
  height: 100%;
  width: 100%;
  z-index: 0;
}
.danger {
  background: #e74c3c;
  color: white;
}
.buttons-group {
  position: absolute;
  top: 10px;
  left: 10px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  z-index: 1000;
}
.btn {
  padding: 10px 14px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.2s ease-in-out;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}
.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 8px rgba(0,0,0,0.15);
}
.primary {
  background: #1A5B93;
  color: white;
}
.secondary {
  background: #5CA08E;
  color: white;
}
.full-width {
  width: 100%;
  margin-top: 10px;
}

/* ===========================
   Formulario de reporte
=========================== */
.formulario-reporte {
  position: absolute;
  top: 80px;
  left: 10px;
  background: #F0F0F0;
  padding: 20px;
  border-radius: 12px;
  width: 280px;
  z-index: 1000;
  box-shadow: 0px 4px 12px rgba(0, 0, 0, 0.25);
}
.formulario-reporte h3 {
  margin-bottom: 15px;
  font-size: 18px;
  color: #4A4A4A;
}
.form-group {
  margin-bottom: 12px;
  display: flex;
  flex-direction: column;
}
.form-group label {
  font-size: 14px;
  margin-bottom: 5px;
  color: #4A4A4A;
}
input,
select,
textarea {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 14px;
  background: white;
}
input:focus,
select:focus,
textarea:focus {
  border-color: #1A5B93;
  outline: none;
  box-shadow: 0px 0px 3px rgba(26, 91, 147, 0.5);
}
textarea {
  resize: none;
}

/* ===========================
   Mensajes emergentes
=========================== */
.message-box {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 20px;
  border-radius: 8px;
  background-color: #5CA08E;
  color: white;
  font-weight: 600;
  z-index: 2000;
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  transition: opacity 0.3s ease;
}
.message-box.error {
  background-color: #EB5757;
}

/* ===========================
   Leyenda de filtros
=========================== */
.filters-legend {
  position: absolute;
  top: 20px;
  right: 15px;
  background: #F0F0F0;
  padding: 15px;
  border-radius: 12px;
  font-size: 14px;
  z-index: 1001;
  box-shadow: 0px 2px 6px rgba(0, 0, 0, 0.2);
  color: #4A4A4A;
}
.filters-legend h4 {
  margin-top: 0;
  margin-bottom: 10px;
  color: #1A5B93;
}
.filters-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.filters-group label {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-weight: 500;
}
.filters-group input[type="checkbox"] {
  margin-right: 8px;
  appearance: none;
  width: 18px;
  height: 18px;
  border: 2px solid #ccc;
  border-radius: 4px;
  position: relative;
  cursor: pointer;
}
.filters-group input[type="checkbox"]:checked {
  background-color: #1A5B93;
  border-color: #1A5B93;
}
.filters-group input[type="checkbox"]:checked::after {
  content: '✔';
  font-size: 12px;
  color: white;
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
}
.legend-box {
  display: inline-block;
  width: 15px;
  height: 15px;
  margin-right: 5px;
  border-radius: 3px;
  border: 1px solid #4A4A4A;
}
.low { background: #75C689; }
.medium { background: #F2C94C; }
.high { background: #EB5757; }
.individual { background: #5CA08E; }
.mt-3 { margin-top: 15px; }

/* ===========================
   Chatbot
=========================== */
.chatbot-toggle {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background: #1A5B93;
  color: white;
  border: none;
  border-radius: 50%;
  width: 55px;
  height: 55px;
  font-size: 22px;
  cursor: pointer;
  box-shadow: 0 4px 8px rgba(0,0,0,0.3);
  z-index: 2000;
  transition: transform 0.2s ease-in-out;
}
.chatbot-toggle:hover {
  transform: scale(1.1);
}
.chatbot-panel {
  position: fixed;
  bottom: 80px;
  right: 20px;
  width: 320px;
  max-height: 400px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 2000;
}
.chatbot-panel h4 {
  background: #1A5B93;
  color: white;
  margin: 0;
  padding: 10px;
  font-size: 16px;
  text-align: center;
}
.chat-window {
  flex: 1;
  padding: 10px;
  overflow-y: auto;
  font-size: 14px;
  display: flex;
  flex-direction: column;
}
.chat-message {
  margin-bottom: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  max-width: 80%;
  word-wrap: break-word;
}
.chat-message.usuario {
  background: #1A5B93;
  color: white;
  align-self: flex-end;
  margin-left: auto;
}
.chat-message.bot {
  background: #F0F0F0;
  color: #333;
  align-self: flex-start;
  margin-right: auto;
}
.chat-input {
  display: flex;
  border-top: 1px solid #ccc;
}
.chat-input input {
  flex: 1;
  border: none;
  padding: 10px;
  font-size: 14px;
}
.chat-input input:focus { outline: none; }
.chat-input button {
  background: #1A5B93;
  color: white;
  border: none;
  padding: 10px 14px;
  cursor: pointer;
}
.chat-input button:hover { background: #144a75; }

/* Animación chatbot */
.slide-enter-active, .slide-leave-active {
  transition: transform 0.3s ease;
}
.slide-enter-from, .slide-enter { transform: translateY(100%); }
.slide-leave-to { transform: translateY(100%); }

/* ===========================
   Responsive (móviles)
=========================== */
@media (max-width: 768px) {
  .buttons-group {
    flex-direction: row;
    width: 90%;
    left: 50%;
    transform: translateX(-50%);
    top: auto;
    bottom: 10px;
    gap: 12px;
    align-items: center;
  }
  .btn {
    width: 100%;
    font-size: 16px;
    padding: 12px 0;
  }
  .formulario-reporte {
    width: 90%;
    left: 50%;
    transform: translateX(-50%);
    top: 10px;
    padding: 15px;
  }
  .filters-legend {
    bottom: 20px;
    right: 15px;
    padding: 10px;
    font-size: 12px;
    width: auto;
  }
  .filters-group {
    flex-direction: row;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
  }
  .filters-group label {
    margin: 0;
    white-space: nowrap;
  }
  .message-box {
    bottom: 80px;
    width: 90%;
  }
  .chatbot-toggle {
    bottom: 80px !important;
  }
  .chatbot-panel {
    bottom: 140px !important;
  }
}
</style>

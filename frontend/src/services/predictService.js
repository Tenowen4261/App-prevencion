import axios from "axios";

const API_URL = "http://localhost:8000"; // Ajusta si usas otro host/puerto

export async function obtenerPrediccion(descripcion) {
  try {
    const response = await axios.post(`${API_URL}/predict`, {
      descripcion: descripcion,
    });
    return response.data;
  } catch (error) {
    console.error("Error al obtener predicción:", error);
    throw error;
  }
}

import axios from "axios";

const API_URL = "http://localhost:8000"; // ajusta si usas otro host/puerto

export const getPrediction = async (descripcion) => {
  try {
    const response = await axios.post(`${API_URL}/predict`, { descripcion });
    return response.data.tipo_predicho;
  } catch (error) {
    console.error("Error obteniendo predicción:", error);
    return null;
  }
};

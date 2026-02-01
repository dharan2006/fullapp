import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000",
  timeout: 60000, // 60 seconds for AI processing
});

export const uploadAndAnalyze = async (file) => {
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await api.post("/api/meetings/analyze", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
};

export const listMeetings = async () => {
  const response = await api.get("/api/meetings/");
  return response.data;
};

export default api;

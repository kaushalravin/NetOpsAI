import api from './api';

export const diagnosisService = {
  runDiagnosis: async (flowId) => {
    try {
      const response = await api.post('/diagnosis', { flow_id: flowId });
      return response.data;
    } catch (error) {
      console.error('Error running diagnosis:', error);
      throw error;
    }
  },

  getDiagnosis: async (diagnosisId) => {
    try {
      const response = await api.get(`/diagnosis/${diagnosisId}`);
      return response.data;
    } catch (error) {
      console.error('Error fetching diagnosis:', error);
      throw error;
    }
  }
};

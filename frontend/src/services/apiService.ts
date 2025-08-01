import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_BASE || '';

class ApiService {
  private baseURL = `${API_BASE}/api`;

  // Dashboard and Analytics
  async getDashboard(daysBack: number = 30): Promise<any> {
    const response = await axios.get(`${this.baseURL}/analytics/dashboard?days=${daysBack}`);
    return response.data;
  }

  async getAnalytics(daysBack: number = 30): Promise<any> {
    const response = await axios.get(`${this.baseURL}/analytics/dashboard?days=${daysBack}`);
    return response.data;
  }

  async getQuestionAnalytics(questionId: number): Promise<any> {
    const response = await axios.get(`${this.baseURL}/analytics/question/${questionId}`);
    return response.data;
  }

  async exportAnalytics(format: string = 'json', type: string = 'summary'): Promise<any> {
    const response = await axios.get(`${this.baseURL}/analytics/export?format=${format}&type=${type}`);
    return response.data;
  }

  // Practice System
  async getPracticeRecommendations(params: {
    subject?: string;
    difficulty?: string;
    count?: number;
  } = {}): Promise<any> {
    const queryParams = new URLSearchParams();
    if (params.subject) queryParams.append('subject', params.subject);
    if (params.difficulty) queryParams.append('difficulty', params.difficulty);
    if (params.count) queryParams.append('count', params.count.toString());

    const response = await axios.get(`${this.baseURL}/practice/recommendations?${queryParams}`);
    return response.data;
  }

  async getAdaptivePractice(params: {
    difficulty?: string;
    count?: number;
  } = {}): Promise<any> {
    const queryParams = new URLSearchParams();
    if (params.difficulty) queryParams.append('difficulty', params.difficulty);
    if (params.count) queryParams.append('count', params.count.toString());

    const response = await axios.get(`${this.baseURL}/practice/adaptive?${queryParams}`);
    return response.data;
  }

  async submitPracticeAnswers(data: {
    answers: Array<{
      question_id: number;
      selected_answer_id?: number;
      time_spent: number;
    }>;
    session_type?: string;
  }): Promise<any> {
    const response = await axios.post(`${this.baseURL}/practice/submit`, data);
    return response.data;
  }

  async getPracticeProgress(): Promise<any> {
    const response = await axios.get(`${this.baseURL}/practice/progress`);
    return response.data;
  }

  // Exam Management
  async getExam(examId: number): Promise<any> {
    const response = await axios.get(`/exam/${examId}`);
    return response.data;
  }

  async startExam(examId: number): Promise<any> {
    const response = await axios.post(`/exam/${examId}/start`);
    return response.data;
  }

  async submitExam(resultId: number, answers: Array<{
    question_id: number;
    selected_answer_id?: number;
    time_spent: number;
  }>): Promise<any> {
    const response = await axios.post(`/exam-result/${resultId}/submit`, { answers });
    return response.data;
  }

  async getExamResults(resultId: number): Promise<any> {
    const response = await axios.get(`/results/${resultId}`);
    return response.data;
  }

  // User Profile
  async updateProfile(profileData: any): Promise<any> {
    const response = await axios.put('/profile', profileData);
    return response.data;
  }

  async getProfile(): Promise<any> {
    const response = await axios.get('/profile');
    return response.data;
  }

  // Admin Functions
  async getUsers(params: {
    page?: number;
    limit?: number;
    role?: string;
  } = {}): Promise<any> {
    const queryParams = new URLSearchParams();
    if (params.page) queryParams.append('page', params.page.toString());
    if (params.limit) queryParams.append('limit', params.limit.toString());
    if (params.role) queryParams.append('role', params.role);

    const response = await axios.get(`/admin/users?${queryParams}`);
    return response.data;
  }

  async createExam(examData: any): Promise<any> {
    const response = await axios.post('/admin/exams', examData);
    return response.data;
  }

  async updateExam(examId: number, examData: any): Promise<any> {
    const response = await axios.put(`/admin/exams/${examId}`, examData);
    return response.data;
  }

  async deleteExam(examId: number): Promise<any> {
    const response = await axios.delete(`/admin/exams/${examId}`);
    return response.data;
  }

  async createQuestion(questionData: any): Promise<any> {
    const response = await axios.post('/admin/questions', questionData);
    return response.data;
  }

  async updateQuestion(questionId: number, questionData: any): Promise<any> {
    const response = await axios.put(`/admin/questions/${questionId}`, questionData);
    return response.data;
  }

  async deleteQuestion(questionId: number): Promise<any> {
    const response = await axios.delete(`/admin/questions/${questionId}`);
    return response.data;
  }

  // Utility Methods
  async getSubjects(): Promise<string[]> {
    const response = await axios.get('/subjects');
    return response.data;
  }

  async getTenantInfo(): Promise<any> {
    const response = await axios.get('/tenant-info');
    return response.data;
  }

  async getSystemHealth(): Promise<any> {
    const response = await axios.get('/health');
    return response.data;
  }
}

const apiService = new ApiService();
export default apiService;
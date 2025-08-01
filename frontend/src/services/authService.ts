import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_BASE || '';

interface LoginRequest {
  email: string;
  password: string;
  tenant_domain: string;
}

interface LoginResponse {
  access_token: string;
  refresh_token: string;
  user: {
    id: number;
    role: string;
    profile: any;
  };
}

interface ConsentRequest {
  consent_given: boolean;
}

class AuthService {
  private baseURL = `${API_BASE}/auth`;

  async login(email: string, password: string, tenantDomain: string): Promise<LoginResponse> {
    const response = await axios.post(`${this.baseURL}/login`, {
      email,
      password,
      tenant_domain: tenantDomain,
    });
    return response.data;
  }

  async logout(): Promise<void> {
    const token = localStorage.getItem('access_token');
    if (token) {
      try {
        await axios.post(`${this.baseURL}/logout`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        });
      } catch (error) {
        console.error('Logout API call failed:', error);
      }
    }
  }

  async refreshToken(): Promise<string> {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await axios.post(`${this.baseURL}/refresh`, {}, {
      headers: { Authorization: `Bearer ${refreshToken}` }
    });

    const newToken = response.data.access_token;
    localStorage.setItem('access_token', newToken);
    return newToken;
  }

  async getCurrentUser(): Promise<any> {
    const token = localStorage.getItem('access_token');
    if (!token) {
      throw new Error('No access token available');
    }

    // For now, decode user info from token or make API call
    // This is a simplified implementation
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return {
        id: payload.sub,
        role: payload.role,
        profile: payload.profile || {}
      };
    } catch (error) {
      throw new Error('Invalid token format');
    }
  }

  async oauthLogin(provider: string, tenantDomain: string): Promise<void> {
    window.location.href = `${this.baseURL}/oauth/login/${provider}?tenant_domain=${tenantDomain}`;
  }

  async samlLogin(tenantDomain: string): Promise<void> {
    window.location.href = `${this.baseURL}/saml/login?tenant_domain=${tenantDomain}`;
  }

  async submitConsent(consentGiven: boolean): Promise<void> {
    const response = await axios.post(`${this.baseURL}/consent`, {
      consent_given: consentGiven,
    });
    return response.data;
  }

  async getConsentInfo(): Promise<any> {
    const response = await axios.get(`${this.baseURL}/consent`);
    return response.data;
  }

  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    const token = localStorage.getItem('access_token');
    const response = await axios.post(`${this.baseURL}/change-password`, {
      current_password: currentPassword,
      new_password: newPassword,
    }, {
      headers: { Authorization: `Bearer ${token}` }
    });
    return response.data;
  }

  // Setup axios interceptor for automatic token refresh
  setupInterceptors(): void {
    axios.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    axios.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const newToken = await this.refreshToken();
            originalRequest.headers.Authorization = `Bearer ${newToken}`;
            return axios(originalRequest);
          } catch (refreshError) {
            // Refresh failed, redirect to login
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            window.location.href = '/login';
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );
  }
}

const authService = new AuthService();
authService.setupInterceptors();

export default authService;
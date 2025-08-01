import React, { useState } from 'react';
import { 
  Box, 
  Card, 
  CardContent, 
  TextField, 
  Button, 
  Typography, 
  Divider,
  Alert,
  InputAdornment,
  IconButton
} from '@mui/material';
import { Visibility, VisibilityOff, School } from '@mui/icons-material';
import { useFormik } from 'formik';
import * as yup from 'yup';
import { Helmet } from 'react-helmet-async';

import { useAuth } from '../../contexts/AuthContext';
import authService from '../../services/authService';

const validationSchema = yup.object({
  email: yup
    .string()
    .email('Enter a valid email')
    .required('Email is required'),
  password: yup
    .string()
    .min(6, 'Password should be at least 6 characters')
    .required('Password is required'),
  tenantDomain: yup
    .string()
    .required('Institution domain is required'),
});

const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const formik = useFormik({
    initialValues: {
      email: '',
      password: '',
      tenantDomain: '',
    },
    validationSchema: validationSchema,
    onSubmit: async (values, { setSubmitting }) => {
      setError(null);
      setSubmitting(true);

      try {
        const success = await login(values.email, values.password, values.tenantDomain);
        if (!success) {
          setError('Login failed. Please check your credentials.');
        }
      } catch (err: any) {
        setError(err.message || 'An unexpected error occurred.');
      } finally {
        setSubmitting(false);
      }
    },
  });

  const handleOAuthLogin = (provider: string) => {
    if (formik.values.tenantDomain) {
      authService.oauthLogin(provider, formik.values.tenantDomain);
    } else {
      setError('Please enter your institution domain first.');
    }
  };

  const handleSAMLLogin = () => {
    if (formik.values.tenantDomain) {
      authService.samlLogin(formik.values.tenantDomain);
    } else {
      setError('Please enter your institution domain first.');
    }
  };

  return (
    <>
      <Helmet>
        <title>Login - FERPA Practice Exam Platform</title>
        <meta name="description" content="Secure login to your practice exam platform" />
      </Helmet>

      <Box
        display="flex"
        justifyContent="center"
        alignItems="center"
        minHeight="100vh"
        bgcolor="background.default"
        p={2}
      >
        <Card sx={{ maxWidth: 400, width: '100%' }}>
          <CardContent sx={{ p: 4 }}>
            {/* Header */}
            <Box textAlign="center" mb={3}>
              <School sx={{ fontSize: 48, color: 'primary.main', mb: 1 }} />
              <Typography variant="h4" component="h1" gutterBottom>
                Welcome Back
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Sign in to your practice exam platform
              </Typography>
            </Box>

            {/* Error Alert */}
            {error && (
              <Alert severity="error" sx={{ mb: 2 }}>
                {error}
              </Alert>
            )}

            {/* Login Form */}
            <form onSubmit={formik.handleSubmit}>
              <TextField
                fullWidth
                id="tenantDomain"
                name="tenantDomain"
                label="Institution Domain"
                placeholder="yourschool.edu"
                value={formik.values.tenantDomain}
                onChange={formik.handleChange}
                onBlur={formik.handleBlur}
                error={formik.touched.tenantDomain && Boolean(formik.errors.tenantDomain)}
                helperText={formik.touched.tenantDomain && formik.errors.tenantDomain}
                margin="normal"
              />

              <TextField
                fullWidth
                id="email"
                name="email"
                label="Email Address"
                type="email"
                value={formik.values.email}
                onChange={formik.handleChange}
                onBlur={formik.handleBlur}
                error={formik.touched.email && Boolean(formik.errors.email)}
                helperText={formik.touched.email && formik.errors.email}
                margin="normal"
              />

              <TextField
                fullWidth
                id="password"
                name="password"
                label="Password"
                type={showPassword ? 'text' : 'password'}
                value={formik.values.password}
                onChange={formik.handleChange}
                onBlur={formik.handleBlur}
                error={formik.touched.password && Boolean(formik.errors.password)}
                helperText={formik.touched.password && formik.errors.password}
                margin="normal"
                InputProps={{
                  endAdornment: (
                    <InputAdornment position="end">
                      <IconButton
                        onClick={() => setShowPassword(!showPassword)}
                        edge="end"
                        aria-label="toggle password visibility"
                      >
                        {showPassword ? <VisibilityOff /> : <Visibility />}
                      </IconButton>
                    </InputAdornment>
                  ),
                }}
              />

              <Button
                color="primary"
                variant="contained"
                fullWidth
                type="submit"
                disabled={formik.isSubmitting}
                sx={{ mt: 2, py: 1.5 }}
              >
                {formik.isSubmitting ? 'Signing In...' : 'Sign In'}
              </Button>
            </form>

            {/* OAuth/SAML Options */}
            <Divider sx={{ my: 3 }}>
              <Typography variant="body2" color="text.secondary">
                Or sign in with
              </Typography>
            </Divider>

            <Box display="flex" flexDirection="column" gap={1}>
              <Button
                variant="outlined"
                fullWidth
                onClick={() => handleOAuthLogin('google')}
                disabled={!formik.values.tenantDomain}
              >
                Google SSO
              </Button>

              <Button
                variant="outlined"
                fullWidth
                onClick={() => handleOAuthLogin('microsoft')}
                disabled={!formik.values.tenantDomain}
              >
                Microsoft SSO
              </Button>

              <Button
                variant="outlined"
                fullWidth
                onClick={handleSAMLLogin}
                disabled={!formik.values.tenantDomain}
              >
                SAML SSO
              </Button>
            </Box>

            {/* Footer */}
            <Box textAlign="center" mt={3}>
              <Typography variant="body2" color="text.secondary">
                By signing in, you agree to our{' '}
                <a href="/terms" style={{ color: 'inherit' }}>Terms of Service</a>{' '}
                and{' '}
                <a href="/privacy" style={{ color: 'inherit' }}>Privacy Policy</a>
              </Typography>
            </Box>
          </CardContent>
        </Card>
      </Box>
    </>
  );
};

export default LoginPage;
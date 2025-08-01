import React from 'react';
import { 
  Box, 
  Grid, 
  Card, 
  CardContent, 
  Typography, 
  Button,
  Chip,
  LinearProgress,
  Alert,
} from '@mui/material';
import {
  TrendingUp,
  Quiz,
  Psychology,
  Timer,
  Star,
  Warning,
} from '@mui/icons-material';
import { useQuery } from 'react-query';
import { Helmet } from 'react-helmet-async';

import apiService from '../../services/apiService';
import { useAuth } from '../../contexts/AuthContext';
import MetricCard from '../../components/Dashboard/MetricCard';
import RecentActivity from '../../components/Dashboard/RecentActivity';
import PerformanceChart from '../../components/Dashboard/PerformanceChart';
import RecommendationsCard from '../../components/Dashboard/RecommendationsCard';

const DashboardPage: React.FC = () => {
  const { user } = useAuth();

  const { data: dashboardData, isLoading, error } = useQuery(
    'dashboard',
    () => apiService.getDashboard(),
    {
      refetchInterval: 300000, // Refresh every 5 minutes
      staleTime: 60000, // Data considered fresh for 1 minute
    }
  );

  if (isLoading) {
    return (
      <Box>
        <Typography variant="h4" gutterBottom>
          Loading Dashboard...
        </Typography>
        <LinearProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error">
        Failed to load dashboard data. Please try refreshing the page.
      </Alert>
    );
  }

  if (!dashboardData) {
    return (
      <Alert severity="info">
        No dashboard data available. Complete some exams to see your progress!
      </Alert>
    );
  }

  return (
    <>
      <Helmet>
        <title>Dashboard - FERPA Practice Exam Platform</title>
        <meta name="description" content="Your personalized practice exam dashboard" />
      </Helmet>

      <Box>
        {/* Header */}
        <Box mb={3}>
          <Typography variant="h4" gutterBottom>
            Welcome back, {user?.profile?.name || 'Student'}!
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Here's your learning progress and recommendations
          </Typography>
        </Box>

        {/* Metrics Overview */}
        <Grid container spacing={3} mb={4}>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Total Exams"
              value={dashboardData.metrics?.total_exams || 0}
              icon={<Quiz />}
              color="primary"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Average Score"
              value={`${dashboardData.metrics?.average_score || 0}%`}
              icon={<TrendingUp />}
              color="success"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Study Time"
              value={`${Math.round((dashboardData.metrics?.time_spent_minutes || 0) / 60)}h`}
              icon={<Timer />}
              color="info"
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <MetricCard
              title="Pass Rate"
              value={`${Math.round(dashboardData.metrics?.pass_rate || 0)}%`}
              icon={<Star />}
              color="warning"
            />
          </Grid>
        </Grid>

        <Grid container spacing={3}>
          {/* Performance Chart */}
          <Grid item xs={12} lg={8}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Performance Over Time
                </Typography>
                <PerformanceChart data={dashboardData.performance_timeline || []} />
              </CardContent>
            </Card>
          </Grid>

          {/* Quick Actions */}
          <Grid item xs={12} lg={4}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Quick Actions
                </Typography>
                <Box display="flex" flexDirection="column" gap={2}>
                  <Button
                    variant="contained"
                    fullWidth
                    startIcon={<Psychology />}
                    href="/practice"
                  >
                    Start Practice Session
                  </Button>
                  <Button
                    variant="outlined"
                    fullWidth
                    startIcon={<Quiz />}
                    href="/exams"
                  >
                    Browse Exams
                  </Button>
                  <Button
                    variant="outlined"
                    fullWidth
                    href="/analytics"
                  >
                    View Detailed Analytics
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Subject Performance */}
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Subject Performance
                </Typography>
                {dashboardData.subject_performance && 
                 Object.keys(dashboardData.subject_performance).length > 0 ? (
                  <Box>
                    {Object.entries(dashboardData.subject_performance).map(([subject, data]: [string, any]) => (
                      <Box key={subject} mb={2}>
                        <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                          <Typography variant="body2" fontWeight={500}>
                            {subject}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            {data.average_score}%
                          </Typography>
                        </Box>
                        <LinearProgress
                          variant="determinate"
                          value={data.average_score}
                          sx={{
                            height: 6,
                            borderRadius: 3,
                            backgroundColor: 'grey.200',
                            '& .MuiLinearProgress-bar': {
                              borderRadius: 3,
                              backgroundColor: data.average_score >= 80 ? 'success.main' : 
                                             data.average_score >= 60 ? 'warning.main' : 'error.main',
                            },
                          }}
                        />
                      </Box>
                    ))}
                  </Box>
                ) : (
                  <Typography variant="body2" color="text.secondary">
                    Complete some exams to see subject performance
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Grid>

          {/* Weak Areas */}
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Areas for Improvement
                </Typography>
                {dashboardData.weak_areas && dashboardData.weak_areas.length > 0 ? (
                  <Box>
                    {dashboardData.weak_areas.slice(0, 5).map((area: any, index: number) => (
                      <Box key={index} mb={2}>
                        <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                          <Typography variant="body2">
                            {area.topic} ({area.subject})
                          </Typography>
                          <Chip
                            size="small"
                            label={`${Math.round(area.mastery_level)}%`}
                            color="warning"
                            icon={<Warning />}
                          />
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          {area.attempts} attempts
                        </Typography>
                      </Box>
                    ))}
                  </Box>
                ) : (
                  <Typography variant="body2" color="text.secondary">
                    No weak areas identified. Keep up the great work!
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Grid>

          {/* Recent Activity */}
          <Grid item xs={12}>
            <RecentActivity 
              activities={dashboardData.recent_results || []}
            />
          </Grid>

          {/* Recommendations */}
          <Grid item xs={12}>
            <RecommendationsCard 
              weakAreas={dashboardData.weak_areas || []}
              strongAreas={dashboardData.strong_areas || []}
              overallProgress={dashboardData.metrics?.average_score || 0}
            />
          </Grid>
        </Grid>
      </Box>
    </>
  );
};

export default DashboardPage;
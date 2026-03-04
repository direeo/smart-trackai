import { Injectable, HttpException, HttpStatus } from '@nestjs/common';
import { PrismaService } from '../prisma';

@Injectable()
export class PredictionsService {
    private readonly aiEngineUrl = process.env.AI_ENGINE_URL || 'http://localhost:8000';

    constructor(private prisma: PrismaService) { }

    async predictAttrition(userId: string) {
        // Get user's HR data
        const hrData = await this.prisma.hRData.findUnique({
            where: { userId },
            include: { user: { include: { team: true } } },
        });

        if (!hrData) {
            throw new HttpException('No HR data found for user', HttpStatus.NOT_FOUND);
        }

        // Call AI engine
        const response = await fetch(`${this.aiEngineUrl}/predict/attrition`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                age: hrData.age,
                business_travel: hrData.businessTravel,
                daily_rate: hrData.dailyRate,
                department: hrData.user.team?.name || 'General',
                distance_from_home: hrData.distanceFromHome,
                education: hrData.education,
                education_field: hrData.educationField,
                environment_satisfaction: hrData.environmentSatisfaction,
                gender: hrData.gender,
                hourly_rate: hrData.hourlyRate,
                job_involvement: hrData.jobInvolvement,
                job_level: hrData.jobLevel,
                job_role: hrData.user.jobTitle || 'Employee',
                job_satisfaction: hrData.jobSatisfaction,
                marital_status: hrData.maritalStatus,
                monthly_income: hrData.monthlyIncome,
                monthly_rate: hrData.monthlyRate,
                num_companies_worked: hrData.numCompaniesWorked,
                over_time: hrData.overTime,
                percent_salary_hike: hrData.percentSalaryHike,
                performance_rating: hrData.performanceRating,
                relationship_satisfaction: hrData.relationshipSatisfaction,
                stock_option_level: hrData.stockOptionLevel,
                total_working_years: hrData.totalWorkingYears,
                training_times_last_year: hrData.trainingTimesLastYear,
                work_life_balance: hrData.workLifeBalance,
                years_at_company: hrData.yearsAtCompany,
                years_in_current_role: hrData.yearsInCurrentRole,
                years_since_last_promotion: hrData.yearsSinceLastPromotion,
                years_with_curr_manager: hrData.yearsWithCurrManager,
            }),
        });

        if (!response.ok) {
            throw new HttpException('AI Engine error', HttpStatus.SERVICE_UNAVAILABLE);
        }

        const prediction = await response.json();

        // Store prediction
        await this.prisma.prediction.create({
            data: {
                userId,
                type: 'ATTRITION',
                riskScore: prediction.risk_score,
                probability: prediction.probability,
                riskLevel: prediction.risk_level,
                explanation: prediction.top_factors,
                advice: prediction.advice,
            },
        });

        return prediction;
    }

    async predictVelocity(teamId: string, input: any) {
        const response = await fetch(`${this.aiEngineUrl}/predict/velocity`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(input),
        });

        if (!response.ok) {
            throw new HttpException('AI Engine error', HttpStatus.SERVICE_UNAVAILABLE);
        }

        return response.json();
    }

    async forecastVelocity(teamId: string) {
        // Get historical sprint data
        const sprints = await this.prisma.sprint.findMany({
            where: { teamId },
            orderBy: { startDate: 'asc' },
            take: 20,
        });

        if (sprints.length < 3) {
            throw new HttpException(
                'At least 3 sprints required for forecasting',
                HttpStatus.BAD_REQUEST,
            );
        }

        const velocityHistory = sprints.map((s) => ({
            sprint_id: s.id,
            completed_velocity: s.completedVelocityFinal,
        }));

        const response = await fetch(`${this.aiEngineUrl}/predict/forecast`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                velocity_history: velocityHistory,
                forecast_periods: 3,
            }),
        });

        if (!response.ok) {
            throw new HttpException('AI Engine error', HttpStatus.SERVICE_UNAVAILABLE);
        }

        const forecast = await response.json();

        // Store forecast
        for (const f of forecast.forecasts) {
            await this.prisma.velocityForecast.create({
                data: {
                    teamId,
                    predictedVelocity: f.predicted_velocity,
                    confidenceLow: f.confidence_lower,
                    confidenceHigh: f.confidence_upper,
                    trend: forecast.trend,
                    advice: forecast.advice,
                    forecastPeriod: f.period,
                },
            });
        }

        return forecast;
    }

    async getUserPredictions(userId: string) {
        return this.prisma.prediction.findMany({
            where: { userId },
            orderBy: { createdAt: 'desc' },
            take: 10,
        });
    }

    async getLatestPrediction(userId: string) {
        return this.prisma.prediction.findFirst({
            where: { userId },
            orderBy: { createdAt: 'desc' },
        });
    }
}

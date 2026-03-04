-- CreateEnum
CREATE TYPE "Role" AS ENUM ('ADMIN', 'MANAGER', 'EMPLOYEE');

-- CreateEnum
CREATE TYPE "KPIType" AS ENUM ('MANAGER', 'EMPLOYEE');

-- CreateEnum
CREATE TYPE "PredictionType" AS ENUM ('ATTRITION', 'PERFORMANCE', 'VELOCITY');

-- CreateEnum
CREATE TYPE "RiskLevel" AS ENUM ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL');

-- CreateTable
CREATE TABLE "Organization" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "description" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "Organization_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "User" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "password" TEXT NOT NULL,
    "firstName" TEXT NOT NULL,
    "lastName" TEXT NOT NULL,
    "role" "Role" NOT NULL DEFAULT 'EMPLOYEE',
    "department" TEXT,
    "jobRole" TEXT,
    "isActive" BOOLEAN NOT NULL DEFAULT true,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "organizationId" TEXT,
    "managerId" TEXT,

    CONSTRAINT "User_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "KPI" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "description" TEXT,
    "type" "KPIType" NOT NULL,
    "targetValue" DOUBLE PRECISION NOT NULL,
    "weight" DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    "unit" TEXT,
    "startDate" TIMESTAMP(3),
    "endDate" TIMESTAMP(3),
    "isActive" BOOLEAN NOT NULL DEFAULT true,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "organizationId" TEXT,

    CONSTRAINT "KPI_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "KPIAssignment" (
    "id" TEXT NOT NULL,
    "currentValue" DOUBLE PRECISION,
    "status" TEXT,
    "notes" TEXT,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "userId" TEXT NOT NULL,
    "kpiId" TEXT NOT NULL,

    CONSTRAINT "KPIAssignment_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "Prediction" (
    "id" TEXT NOT NULL,
    "type" "PredictionType" NOT NULL,
    "riskScore" DOUBLE PRECISION NOT NULL,
    "probability" DOUBLE PRECISION NOT NULL,
    "riskLevel" "RiskLevel" NOT NULL,
    "explanation" JSONB NOT NULL,
    "advice" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "userId" TEXT NOT NULL,

    CONSTRAINT "Prediction_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "HRData" (
    "id" TEXT NOT NULL,
    "age" INTEGER NOT NULL,
    "businessTravel" TEXT NOT NULL,
    "dailyRate" INTEGER NOT NULL,
    "distanceFromHome" INTEGER NOT NULL,
    "education" INTEGER NOT NULL,
    "educationField" TEXT NOT NULL,
    "environmentSatisfaction" INTEGER NOT NULL,
    "gender" TEXT NOT NULL,
    "hourlyRate" INTEGER NOT NULL,
    "jobInvolvement" INTEGER NOT NULL,
    "jobLevel" INTEGER NOT NULL,
    "jobSatisfaction" INTEGER NOT NULL,
    "maritalStatus" TEXT NOT NULL,
    "monthlyIncome" INTEGER NOT NULL,
    "monthlyRate" INTEGER NOT NULL,
    "numCompaniesWorked" INTEGER NOT NULL,
    "overTime" TEXT NOT NULL,
    "percentSalaryHike" INTEGER NOT NULL,
    "performanceRating" INTEGER NOT NULL,
    "relationshipSatisfaction" INTEGER NOT NULL,
    "stockOptionLevel" INTEGER NOT NULL,
    "totalWorkingYears" INTEGER NOT NULL,
    "trainingTimesLastYear" INTEGER NOT NULL,
    "workLifeBalance" INTEGER NOT NULL,
    "yearsAtCompany" INTEGER NOT NULL,
    "yearsInCurrentRole" INTEGER NOT NULL,
    "yearsSinceLastPromotion" INTEGER NOT NULL,
    "yearsWithCurrManager" INTEGER NOT NULL,
    "updatedAt" TIMESTAMP(3) NOT NULL,
    "userId" TEXT NOT NULL,

    CONSTRAINT "HRData_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "Sprint" (
    "id" TEXT NOT NULL,
    "sprintName" TEXT NOT NULL,
    "sprintState" TEXT NOT NULL,
    "startDate" TIMESTAMP(3) NOT NULL,
    "endDate" TIMESTAMP(3) NOT NULL,
    "completeDate" TIMESTAMP(3),
    "totalIssues" INTEGER NOT NULL,
    "completedIssuesCount" INTEGER NOT NULL,
    "puntedIssues" INTEGER NOT NULL,
    "issuesNotCompleted" INTEGER NOT NULL,
    "completedVelocityInitial" DOUBLE PRECISION NOT NULL,
    "completedVelocityFinal" DOUBLE PRECISION NOT NULL,
    "numDevelopers" INTEGER NOT NULL,
    "sprintLength" INTEGER NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "teamId" TEXT,

    CONSTRAINT "Sprint_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "VelocityForecast" (
    "id" TEXT NOT NULL,
    "predictedVelocity" DOUBLE PRECISION NOT NULL,
    "confidenceLow" DOUBLE PRECISION NOT NULL,
    "confidenceHigh" DOUBLE PRECISION NOT NULL,
    "trend" TEXT NOT NULL,
    "advice" TEXT NOT NULL,
    "forecastPeriod" INTEGER NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "teamId" TEXT,

    CONSTRAINT "VelocityForecast_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "User_email_key" ON "User"("email");

-- CreateIndex
CREATE UNIQUE INDEX "KPIAssignment_userId_kpiId_key" ON "KPIAssignment"("userId", "kpiId");

-- CreateIndex
CREATE UNIQUE INDEX "HRData_userId_key" ON "HRData"("userId");

-- AddForeignKey
ALTER TABLE "User" ADD CONSTRAINT "User_organizationId_fkey" FOREIGN KEY ("organizationId") REFERENCES "Organization"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "User" ADD CONSTRAINT "User_managerId_fkey" FOREIGN KEY ("managerId") REFERENCES "User"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "KPI" ADD CONSTRAINT "KPI_organizationId_fkey" FOREIGN KEY ("organizationId") REFERENCES "Organization"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "KPIAssignment" ADD CONSTRAINT "KPIAssignment_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "KPIAssignment" ADD CONSTRAINT "KPIAssignment_kpiId_fkey" FOREIGN KEY ("kpiId") REFERENCES "KPI"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "Prediction" ADD CONSTRAINT "Prediction_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "HRData" ADD CONSTRAINT "HRData_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE;

import { Injectable, NotFoundException } from '@nestjs/common';
import { PrismaService } from '../prisma';
import { CreateKPIDto, UpdateKPIDto, AssignKPIDto, UpdateKPIAssignmentDto } from './dto';

@Injectable()
export class KPIsService {
    constructor(private prisma: PrismaService) { }

    async create(dto: CreateKPIDto) {
        return this.prisma.kPI.create({
            data: {
                name: dto.name,
                description: dto.description,
                type: dto.type,
                targetValue: dto.targetValue,
                weight: dto.weight || 1.0,
                unit: dto.unit,
                startDate: dto.startDate,
                endDate: dto.endDate,
                organizationId: dto.organizationId,
            },
        });
    }

    async findAll(organizationId?: string) {
        return this.prisma.kPI.findMany({
            where: organizationId ? { organizationId } : {},
            include: {
                assignments: {
                    include: {
                        user: {
                            select: { id: true, firstName: true, lastName: true, email: true },
                        },
                    },
                },
            },
        });
    }

    async findOne(id: string) {
        const kpi = await this.prisma.kPI.findUnique({
            where: { id },
            include: {
                assignments: {
                    include: {
                        user: {
                            select: { id: true, firstName: true, lastName: true, email: true },
                        },
                    },
                },
            },
        });

        if (!kpi) {
            throw new NotFoundException('KPI not found');
        }

        return kpi;
    }

    async update(id: string, dto: UpdateKPIDto) {
        await this.findOne(id);

        return this.prisma.kPI.update({
            where: { id },
            data: dto,
        });
    }

    async remove(id: string) {
        await this.findOne(id);
        return this.prisma.kPI.delete({ where: { id } });
    }

    async assignToUser(dto: AssignKPIDto) {
        return this.prisma.kPIAssignment.create({
            data: {
                userId: dto.userId,
                kpiId: dto.kpiId,
                currentValue: dto.currentValue,
                status: this.calculateStatus(dto.currentValue, await this.findOne(dto.kpiId)),
            },
            include: {
                kpi: true,
                user: {
                    select: { id: true, firstName: true, lastName: true },
                },
            },
        });
    }

    async updateAssignment(userId: string, kpiId: string, dto: UpdateKPIAssignmentDto) {
        const kpi = await this.findOne(kpiId);

        return this.prisma.kPIAssignment.update({
            where: { userId_kpiId: { userId, kpiId } },
            data: {
                currentValue: dto.currentValue,
                notes: dto.notes,
                status: dto.currentValue ? this.calculateStatus(dto.currentValue, kpi) : undefined,
            },
            include: {
                kpi: true,
            },
        });
    }

    async getUserKPIs(userId: string) {
        return this.prisma.kPIAssignment.findMany({
            where: { userId },
            include: {
                kpi: true,
            },
        });
    }

    async getTeamKPIs(managerId: string) {
        // Find the team managed by this user
        const manager = await this.prisma.user.findUnique({
            where: { id: managerId },
            include: { managedTeam: true },
        });

        if (!manager?.managedTeam) {
            return [];
        }

        // Find all team members
        const teamMembers = await this.prisma.user.findMany({
            where: { teamId: manager.managedTeam.id },
            select: { id: true },
        });

        const memberIds = teamMembers.map((m) => m.id);

        return this.prisma.kPIAssignment.findMany({
            where: { userId: { in: memberIds } },
            include: {
                kpi: true,
                user: {
                    select: { id: true, firstName: true, lastName: true },
                },
            },
        });
    }

    private calculateStatus(currentValue: number | undefined, kpi: any): string {
        if (!currentValue || !kpi.targetValue) return 'unknown';

        const percentage = (currentValue / kpi.targetValue) * 100;

        if (percentage >= 90) return 'on_track';
        if (percentage >= 70) return 'at_risk';
        return 'behind';
    }
}

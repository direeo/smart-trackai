import { Controller, Get, UseGuards } from '@nestjs/common';
import { AuthGuard } from '@nestjs/passport';
import { PrismaService } from '../prisma/prisma.service';
import { CurrentUser, RolesGuard, Roles, Role } from '../auth';

@Controller('users')
@UseGuards(AuthGuard('jwt'))
export class UsersController {
    constructor(private prisma: PrismaService) { }

    @Get('team')
    @UseGuards(RolesGuard)
    @Roles(Role.MANAGER)
    async getTeamMembers(@CurrentUser('id') managerId: string) {
        // Find the team managed by this user
        const manager = await this.prisma.user.findUnique({
            where: { id: managerId },
            include: { managedTeam: true },
        });

        if (!manager?.managedTeam) {
            return [];
        }

        // Find all team members
        const members = await this.prisma.user.findMany({
            where: { teamId: manager.managedTeam.id },
            select: {
                id: true,
                firstName: true,
                lastName: true,
                email: true,
                jobTitle: true,
                kpiAssignments: {
                    include: { kpi: true },
                },
            },
        });

        return members;
    }
}

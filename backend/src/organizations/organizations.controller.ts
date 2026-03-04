import { Controller, Get, Param, Query } from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';

@Controller('organizations')
export class OrganizationsController {
    constructor(private prisma: PrismaService) { }

    @Get()
    async findAll() {
        const orgs = await this.prisma.organization.findMany({
            where: { isActive: true },
            orderBy: { name: 'asc' },
            select: { id: true, name: true },
        });
        return orgs;
    }

    @Get(':id/teams')
    async getTeams(@Param('id') id: string) {
        const teams = await this.prisma.team.findMany({
            where: { organizationId: id, isActive: true },
            orderBy: { name: 'asc' },
            select: { id: true, name: true },
        });
        return teams;
    }
}

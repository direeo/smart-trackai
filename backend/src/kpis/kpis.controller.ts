import {
    Controller,
    Get,
    Post,
    Put,
    Delete,
    Body,
    Param,
    UseGuards,
    Query,
} from '@nestjs/common';
import { AuthGuard } from '@nestjs/passport';
import { KPIsService } from './kpis.service';
import { CreateKPIDto, UpdateKPIDto, AssignKPIDto, UpdateKPIAssignmentDto } from './dto';
import { Roles, CurrentUser, RolesGuard, Role } from '../auth';

@Controller('kpis')
@UseGuards(AuthGuard('jwt'))
export class KPIsController {
    constructor(private kpisService: KPIsService) { }

    @Post()
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER, Role.EMPLOYEE)
    create(@Body() dto: CreateKPIDto) {
        return this.kpisService.create(dto);
    }

    @Get()
    findAll(@Query('organizationId') organizationId?: string) {
        return this.kpisService.findAll(organizationId);
    }

    @Get('my')
    getMyKPIs(@CurrentUser('id') userId: string) {
        return this.kpisService.getUserKPIs(userId);
    }

    @Get('team')
    @UseGuards(RolesGuard)
    @Roles(Role.MANAGER, Role.ADMIN)
    getTeamKPIs(@CurrentUser('id') managerId: string) {
        return this.kpisService.getTeamKPIs(managerId);
    }

    @Get(':id')
    findOne(@Param('id') id: string) {
        return this.kpisService.findOne(id);
    }

    @Put(':id')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER)
    update(@Param('id') id: string, @Body() dto: UpdateKPIDto) {
        return this.kpisService.update(id, dto);
    }

    @Delete(':id')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN)
    remove(@Param('id') id: string) {
        return this.kpisService.remove(id);
    }

    @Post('assign')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER, Role.EMPLOYEE)
    assignToUser(@Body() dto: AssignKPIDto) {
        return this.kpisService.assignToUser(dto);
    }

    @Put('assignment/:userId/:kpiId')
    updateAssignment(
        @Param('userId') userId: string,
        @Param('kpiId') kpiId: string,
        @Body() dto: UpdateKPIAssignmentDto,
    ) {
        return this.kpisService.updateAssignment(userId, kpiId, dto);
    }
}

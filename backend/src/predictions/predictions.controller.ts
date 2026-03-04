import { Controller, Post, Get, Param, Body, UseGuards } from '@nestjs/common';
import { AuthGuard } from '@nestjs/passport';
import { PredictionsService } from './predictions.service';
import { Roles, CurrentUser, RolesGuard, Role } from '../auth';

@Controller('predictions')
@UseGuards(AuthGuard('jwt'))
export class PredictionsController {
    constructor(private predictionsService: PredictionsService) { }

    // IMPORTANT: Static routes must come BEFORE dynamic routes!
    // /attrition/me must be defined before /attrition/:userId

    @Post('attrition/me')
    predictMyAttrition(@CurrentUser('id') userId: string) {
        return this.predictionsService.predictAttrition(userId);
    }

    @Post('attrition/:userId')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER)
    predictAttrition(@Param('userId') userId: string) {
        return this.predictionsService.predictAttrition(userId);
    }

    @Post('velocity/:teamId')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER)
    predictVelocity(@Param('teamId') teamId: string, @Body() input: any) {
        return this.predictionsService.predictVelocity(teamId, input);
    }

    @Post('forecast/:teamId')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER)
    forecastVelocity(@Param('teamId') teamId: string) {
        return this.predictionsService.forecastVelocity(teamId);
    }

    @Get('my')
    getMyPredictions(@CurrentUser('id') userId: string) {
        return this.predictionsService.getUserPredictions(userId);
    }

    @Get('my/latest')
    getMyLatestPrediction(@CurrentUser('id') userId: string) {
        return this.predictionsService.getLatestPrediction(userId);
    }

    @Get('user/:userId')
    @UseGuards(RolesGuard)
    @Roles(Role.ADMIN, Role.MANAGER)
    getUserPredictions(@Param('userId') userId: string) {
        return this.predictionsService.getUserPredictions(userId);
    }
}

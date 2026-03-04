import { IsString, IsNumber, IsOptional, IsEnum, IsDate, IsBoolean } from 'class-validator';
import { Type } from 'class-transformer';

export enum KPIType {
    MANAGER = 'MANAGER',
    EMPLOYEE = 'EMPLOYEE',
}

export class CreateKPIDto {
    @IsString()
    name: string;

    @IsOptional()
    @IsString()
    description?: string;

    @IsEnum(KPIType)
    type: KPIType;

    @IsNumber()
    targetValue: number;

    @IsOptional()
    @IsNumber()
    weight?: number;

    @IsOptional()
    @IsString()
    unit?: string;

    @IsOptional()
    @Type(() => Date)
    @IsDate()
    startDate?: Date;

    @IsOptional()
    @Type(() => Date)
    @IsDate()
    endDate?: Date;

    @IsOptional()
    @IsString()
    organizationId?: string;
}

export class UpdateKPIDto {
    @IsOptional()
    @IsString()
    name?: string;

    @IsOptional()
    @IsString()
    description?: string;

    @IsOptional()
    @IsNumber()
    targetValue?: number;

    @IsOptional()
    @IsNumber()
    weight?: number;

    @IsOptional()
    @IsBoolean()
    isActive?: boolean;
}

export class AssignKPIDto {
    @IsString()
    userId: string;

    @IsString()
    kpiId: string;

    @IsOptional()
    @IsNumber()
    currentValue?: number;
}

export class UpdateKPIAssignmentDto {
    @IsOptional()
    @IsNumber()
    currentValue?: number;

    @IsOptional()
    @IsString()
    notes?: string;
}

import { Injectable, UnauthorizedException, ConflictException } from '@nestjs/common';
import { JwtService } from '@nestjs/jwt';
import * as bcrypt from 'bcrypt';
import { PrismaService } from '../prisma';
import { RegisterDto, LoginDto, AuthResponse, Role } from './dto';

@Injectable()
export class AuthService {
    constructor(
        private prisma: PrismaService,
        private jwtService: JwtService,
    ) { }

    async register(dto: RegisterDto): Promise<AuthResponse> {
        // Check if user exists
        const existingUser = await this.prisma.user.findUnique({
            where: { email: dto.email },
        });

        if (existingUser) {
            throw new ConflictException('User with this email already exists');
        }

        // If registering as MANAGER, check if team already has a manager
        if (dto.role === Role.MANAGER && dto.teamId) {
            const team = await this.prisma.team.findUnique({
                where: { id: dto.teamId },
                include: { manager: true },
            });

            if (team?.managerId) {
                throw new ConflictException('This team already has a manager. Each team can only have one manager.');
            }
        }

        // Hash password
        const hashedPassword = await bcrypt.hash(dto.password, 10);

        // Create user
        const user = await this.prisma.user.create({
            data: {
                email: dto.email,
                password: hashedPassword,
                firstName: dto.firstName,
                lastName: dto.lastName,
                role: dto.role || Role.EMPLOYEE,
                organizationId: dto.organizationId,
                teamId: dto.teamId,
                jobTitle: dto.jobTitle,
            },
        });

        // If registering as MANAGER, set this user as the team's manager
        if (dto.role === Role.MANAGER && dto.teamId) {
            await this.prisma.team.update({
                where: { id: dto.teamId },
                data: { managerId: user.id },
            });
        }

        // Generate token
        const accessToken = this.generateToken(user.id, user.email, user.role as Role);

        return {
            accessToken,
            user: {
                id: user.id,
                email: user.email,
                firstName: user.firstName,
                lastName: user.lastName,
                role: user.role as Role,
            },
        };
    }

    async login(dto: LoginDto): Promise<AuthResponse> {
        const user = await this.prisma.user.findUnique({
            where: { email: dto.email },
        });

        if (!user) {
            throw new UnauthorizedException('Invalid credentials');
        }

        const passwordValid = await bcrypt.compare(dto.password, user.password);

        if (!passwordValid) {
            throw new UnauthorizedException('Invalid credentials');
        }

        const accessToken = this.generateToken(user.id, user.email, user.role as Role);

        return {
            accessToken,
            user: {
                id: user.id,
                email: user.email,
                firstName: user.firstName,
                lastName: user.lastName,
                role: user.role as Role,
            },
        };
    }

    async validateUser(userId: string) {
        return this.prisma.user.findUnique({
            where: { id: userId },
            select: {
                id: true,
                email: true,
                firstName: true,
                lastName: true,
                role: true,
                organizationId: true,
            },
        });
    }

    private generateToken(userId: string, email: string, role: Role): string {
        return this.jwtService.sign({
            sub: userId,
            email,
            role,
        });
    }
}

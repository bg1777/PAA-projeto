import { Controller, Post, Body, Headers } from '@nestjs/common';
import { AiService } from './ai.service';
import type { ChatRequest } from './ai.interface';

@Controller('chat')
export class AiController {
  constructor(private readonly aiService: AiService) {}

  @Post()
  async chat(
    @Body() request: ChatRequest,
    @Headers('user-id') userId?: string
  ) {
    const id = userId || 'anonymous';
    return await this.aiService.chat(request, id);
  }
}

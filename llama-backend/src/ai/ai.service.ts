import { Injectable } from '@nestjs/common';
import type { ChatRequest, ChatResponse } from './ai.interface';
import { spawn } from 'child_process';
import { PrismaService } from '../database/prisma.service';

@Injectable()
export class AiService {
  constructor(private prisma: PrismaService) {}

  async chat(request: ChatRequest, userId: string): Promise<ChatResponse> {
    // Salva a mensagem do usuário
    const lastMessage = request.messages[request.messages.length - 1];
    
    await this.prisma.chat.create({
      data: {
        userId,
        role: 'user',
        content: lastMessage.content,
      },
    });

    // Faz inferência
    const response = await this.inferWithPython(request);

    // Salva resposta do modelo
    await this.prisma.chat.create({
      data: {
        userId,
        role: 'assistant',
        content: response.generated_text,
      },
    });

    return response;
  }

  private inferWithPython(request: ChatRequest): Promise<ChatResponse> {
    return new Promise((resolve, reject) => {
      const python = spawn('python3', ['./scripts/infer.py', JSON.stringify(request)]);
      let result = '';
      let error = '';

      python.stdout.on('data', (data) => {
        result += data.toString();
      });

      python.stderr.on('data', (data) => {
        error += data.toString();
        console.error(`Python error: ${data}`);
      });

      python.on('close', (code) => {
        if (code !== 0) {
          reject(new Error(`Python script failed: ${error}`));
          return;
        }
        try {
          resolve(JSON.parse(result));
        } catch (e) {
          reject(new Error(`Failed to parse Python output: ${result}`));
        }
      });
    });
  }
}

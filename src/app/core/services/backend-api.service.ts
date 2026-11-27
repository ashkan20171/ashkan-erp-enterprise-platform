import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface ApiHealth { status: string; service: string; timestamp: string; }
export interface AiRemoteResponse { answer: string; provider: string; requires_approval: boolean; }

@Injectable({ providedIn: 'root' })
export class BackendApiService {
  private readonly http = inject(HttpClient);
  readonly baseUrl = 'http://127.0.0.1:8000/api/v1';

  health(): Observable<ApiHealth> { return this.http.get<ApiHealth>(`${this.baseUrl}/health`); }
  askAi(question: string): Observable<AiRemoteResponse> { return this.http.post<AiRemoteResponse>(`${this.baseUrl}/ai/ask`, { question }); }
  get<T>(path: string): Observable<T> { return this.http.get<T>(this.toUrl(path)); }
  post<T>(path: string, body: unknown): Observable<T> { return this.http.post<T>(this.toUrl(path), body); }
  put<T>(path: string, body: unknown): Observable<T> { return this.http.put<T>(this.toUrl(path), body); }
  patch<T>(path: string, body: unknown): Observable<T> { return this.http.patch<T>(this.toUrl(path), body); }
  delete<T>(path: string): Observable<T> { return this.http.delete<T>(this.toUrl(path)); }
  private toUrl(path: string): string { return path.startsWith('http') ? path : path.startsWith('/api/v1') ? `http://127.0.0.1:8000${path}` : `${this.baseUrl}${path.startsWith('/') ? path : `/${path}`}`; }
}

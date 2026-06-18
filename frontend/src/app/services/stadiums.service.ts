import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class StadiumsService {
    private api = 'http://localhost:8000';

    constructor(private http: HttpClient) {}

    getStadiumLocations(): Observable<any[]> {
        return this.http.get<any[]>(`${this.api}/stadium-locations`);
    }

    getTeamsByDivision(): Observable<any[]> {
        return this.http.get<any[]>(`${this.api}/teams-by-division`);
    }

    getTeamsByLeague(): Observable<any[]> {
        return this.http.get<any[]>(`${this.api}/teams-by-league`);
    }
}
import { Component, OnInit, ElementRef, ViewChild } from '@angular/core';
import { StadiumsService } from '../../services/stadiums.service';
import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

@Component({
  selector: 'app-dashboard',
  standalone: false,
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css',
})
export class Dashboard implements OnInit {
  @ViewChild('leagueChart') leagueChartRef!: ElementRef;
  @ViewChild('divisionChart') divisionChartRef!: ElementRef;

  stadiums: any[] = [];
  teamsByDivision: any[] = [];
  teamsByLeague: any[] = [];
  activeTab = 'stadiums';

  constructor(private stadiumsService: StadiumsService) {}

  ngOnInit() {
    this.stadiumsService.getStadiumLocations().subscribe(d => this.stadiums = d);
    this.stadiumsService.getTeamsByDivision().subscribe(d => this.teamsByDivision = d);
    this.stadiumsService.getTeamsByLeague().subscribe(d => {
      this.teamsByLeague = d;
    });
  }

  setTab(tab: string) {
    this.activeTab = tab;
    if (tab === 'charts') {
      setTimeout(() => this.renderCharts(), 100);
    }
  }

  renderCharts() {
    new Chart(this.leagueChartRef.nativeElement, {
      type: 'bar',
      data: {
        labels: this.teamsByLeague.map(r => r.LEAGUE || r.league),
        datasets: [{
          label: 'Teams per League',
          data: this.teamsByLeague.map(r => r.TEAM_COUNT || r.team_count),
          backgroundColor: '#4f86c6'
        }]
      }
    });

    new Chart(this.divisionChartRef.nativeElement, {
      type: 'doughnut',
      data: {
        labels: this.teamsByDivision.map(r => r.DIVISION || r.division),
        datasets: [{
          data: this.teamsByDivision.map(r => r.TEAM_COUNT || r.team_count),
          backgroundColor: ['#4f86c6','#e07b54','#5cb85c','#f0ad4e','#9b59b6','#1abc9c']
        }]
      }
    });
  }
}

import { NgModule, provideBrowserGlobalErrorListeners } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { provideHttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';

import { App } from './app';
import { Dashboard } from './components/dashboard/dashboard';

@NgModule({
  declarations: [App, Dashboard],
  imports: [BrowserModule, CommonModule],
  providers: [provideBrowserGlobalErrorListeners(), provideHttpClient()],
  bootstrap: [App],
})
export class AppModule {}

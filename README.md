# PDF Merger      

## Overview
This is a Flask-based web application that allows users to upload multiple PDF files, preview them, merge them into a single PDF, and download the merged result. The application features user-specific file storage and automatic cleanup of old files.

## Tech Stack:
**Backend**:    
Python (Flask), PyPDF2    
**Frontend**:    
HTML/CSS/JavaScript    

## Features
**User-specific storage**: Each user gets their own temporary folder for uploads and merged files.    
**PDF Preview**: View individual PDFs or the merged result before downloading.    
**File Management**: Delete individual files or clear all uploads.    
**Automatic Cleanup**: Files older than 1 hour are automatically deleted.    
**Simple Interface**: Easy-to-use web interface for all operations.    

## Workflow
Upload PDF files.   
Preview individual files.    
Merge all uploaded files.    
Preview the merged result.    
Download the merged PDF.    

## File Structure
**uploads/** - Temporary storage for user uploads (organized by user session).    
**merged_outputs/** - Temporary storage for merged PDFs (organized by user session).    
**app.py** - Main application file.    
**templates/** - HTML templates (should contain index.html).     

## Configuration
**BASE_UPLOAD_FOLDER** - Path for upload storage.    
**BASE_MERGED_FOLDER** - Path for merged PDF storage.    
**app.secret_key** - Secret key for session management.    

## Cleanup Process
The application runs a background thread that:
Deletes user folders older than 1 hour.    
Runs automatically every hour.    
Handles both upload and merged file directories.     

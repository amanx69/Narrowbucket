# NarrowBucket

> A self-hosted image and video storage backend
---

## About
 
**NarrowBucket** is a  media storage API that allows users to upload, manage, and retrieve images and videos securely. Built with Django REST Framework and MinIO as S3-compatible object storage, it handles everything from compression to soft-deletion all running on your own server.

---


## Features
 
- **Image Upload & Storage** Upload images with automatic compression via Pillow
- **Video Upload & Storage** Upload videos with FFmpeg-powered compression
- **Soft Delete** Files are soft-deleted first, permanently removed via background tasks
- **Async Processing** Celery + Redis for background compression and deletion tasks
- **JWT Authentication** Secure access with rotating refresh tokens
- **MinIO Storage** Self-hosted S3-compatible object storage

---

## Tech Stack
 
| Layer | Technology |
|---|---|
| Backend | Django, Django REST Framework |
| Storage | MinIO (S3-compatible) |
| Auth | JWT (SimpleJWT) |
| Task Queue | Celery + Redis |
| Image Processing | Pillow |
| Video Processing | FFmpeg |
| Database | PostgreSQL |
| Deployment | Docker (in Future)|




---
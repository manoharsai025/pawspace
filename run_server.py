#!/usr/bin/env python
"""Run the Pet Community server with web interface."""
import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("🐾 Pet Community - Starting Server")
    print("=" * 60)
    print("\n📍 Server will be available at:")
    print("   - Web Interface: http://localhost:8000/")
    print("   - API Docs: http://localhost:8000/docs")
    print("\n🔑 Get an invite code:")
    print("   head -1 invites.txt")
    print("\n📧 Check verification codes:")
    print("   tail -f verification_codes.log")
    print("\n" + "=" * 60 + "\n")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

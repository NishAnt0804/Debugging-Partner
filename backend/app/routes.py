"""
API routes for the debugging partner application.
"""

from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timezone
from bson import ObjectId
from typing import List

from .models import DebugRequest, DebugResponse, DebugSessionSummary, StaticAnalysisResult
from .database import Database
from .ai_engine import analyze_error
from .static_analysis import analyze_code_static

router = APIRouter(prefix="/api", tags=["debugging"])

COLLECTION = "debug_sessions"


@router.post("/debug", response_model=DebugResponse, status_code=status.HTTP_201_CREATED)
async def debug_code(request: DebugRequest):
    """Analyze code using runtime error patterns, static analysis, or both."""
    mode = request.analysis_mode.value
    error_msg = (request.error_message or "").strip()
    lang = request.language.value

    # If no error message, force static mode
    if not error_msg and mode == "runtime":
        mode = "static"
    if not error_msg and mode == "full":
        mode = "static"

    # ── Runtime error analysis ──
    if mode in ("runtime", "full") and error_msg:
        analysis = analyze_error(
            code=request.code,
            error_message=error_msg,
            language=lang,
        )
    else:
        # Provide sensible defaults when runtime analysis is skipped
        analysis = {
            "error_type": "Static Analysis",
            "explanation": f"No runtime error provided. Performed static code analysis on your {lang} code.",
            "root_cause": "See the static analysis issues below for details.",
            "suggestions": [
                "Review each issue reported by the static analyzer.",
                "Fix errors first, then address warnings.",
                "Consider info-level suggestions for code quality.",
            ],
            "fixed_code": request.code,
            "confidence": 0.75,
        }

    # ── Static code analysis ──
    static_result = None
    if mode in ("static", "full"):
        static_raw = analyze_code_static(request.code, lang)
        static_result = StaticAnalysisResult(**static_raw)

        # Boost confidence if static analysis found issues
        if static_raw["issue_count"] > 0 and mode == "full":
            # Merge static suggestions into the main suggestions
            top_issues = static_raw["issues"][:3]
            for issue in top_issues:
                hint = f"[Line {issue['line']}] {issue['message']} → {issue['fix']}"
                if hint not in analysis["suggestions"]:
                    analysis["suggestions"].append(hint)

    # Build session document
    session = {
        "code": request.code,
        "error_message": error_msg,
        "language": lang,
        "analysis_mode": mode,
        "error_type": analysis["error_type"],
        "explanation": analysis["explanation"],
        "root_cause": analysis["root_cause"],
        "suggestions": analysis["suggestions"],
        "fixed_code": analysis["fixed_code"],
        "confidence": analysis["confidence"],
        "static_analysis": static_result.model_dump() if static_result else None,
        "created_at": datetime.now(timezone.utc),
    }

    # Save to MongoDB
    collection = Database.get_collection(COLLECTION)
    result = await collection.insert_one(session)

    session["id"] = str(result.inserted_id)
    return DebugResponse(**session)


@router.get("/history", response_model=List[DebugSessionSummary])
async def get_history(limit: int = 20, skip: int = 0):
    """Retrieve debugging session history."""
    collection = Database.get_collection(COLLECTION)
    cursor = collection.find(
        {},
        {"language": 1, "error_type": 1, "error_message": 1, "created_at": 1},
    ).sort("created_at", -1).skip(skip).limit(limit)

    sessions = []
    async for doc in cursor:
        sessions.append(DebugSessionSummary(
            id=str(doc["_id"]),
            language=doc["language"],
            error_type=doc["error_type"],
            error_message=doc["error_message"][:100],
            created_at=doc["created_at"],
        ))
    return sessions


@router.get("/history/{session_id}", response_model=DebugResponse)
async def get_session(session_id: str):
    """Retrieve a specific debugging session."""
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid session ID format")

    collection = Database.get_collection(COLLECTION)
    doc = await collection.find_one({"_id": obj_id})

    if not doc:
        raise HTTPException(status_code=404, detail="Session not found")

    return DebugResponse(
        id=str(doc["_id"]),
        code=doc["code"],
        error_message=doc.get("error_message", ""),
        language=doc["language"],
        analysis_mode=doc.get("analysis_mode", "full"),
        error_type=doc["error_type"],
        explanation=doc["explanation"],
        root_cause=doc["root_cause"],
        suggestions=doc["suggestions"],
        fixed_code=doc["fixed_code"],
        confidence=doc["confidence"],
        static_analysis=doc.get("static_analysis"),
        created_at=doc["created_at"],
    )


@router.delete("/history/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(session_id: str):
    """Delete a debugging session."""
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid session ID format")

    collection = Database.get_collection(COLLECTION)
    result = await collection.delete_one({"_id": obj_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Session not found")

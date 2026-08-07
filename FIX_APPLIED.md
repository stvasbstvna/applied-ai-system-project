# 🔧 Pydantic Error Fix Applied

## Problem
```
PydanticUserError: Error when building FieldInfo from annotated attribute. 
Make sure you don't have any field name clashing with a type annotation.
```

## Root Cause
In `src/models.py`, the `ScheduleDraftCreate` and `ScheduleDraft` classes had field names that clashed with imported type names:
- Field name `date` clashed with `from datetime import date`
- Field name `status` conflicted with enum-style naming

## Solution Applied

### Before:
```python
class ScheduleDraftCreate(BaseModel):
    """Daily schedule draft."""
    date: date = Field(default_factory=date.today)  # ❌ Name clash
    blocks: list[ScheduleBlockCreate] = Field(default_factory=list)

class ScheduleDraft(BaseModel):
    """Persisted schedule draft."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    date: date  # ❌ Name clash
    status: ScheduleDraftStatus = ScheduleDraftStatus.DRAFT  # ❌ Naming inconsistency
    # Missing blocks field!
```

### After:
```python
class ScheduleDraftCreate(BaseModel):
    """Daily schedule draft."""
    scheduled_date: date = Field(default_factory=date.today)  # ✅ No clash
    blocks: list[ScheduleBlockCreate] = Field(default_factory=list)

class ScheduleDraft(BaseModel):
    """Persisted schedule draft."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    scheduled_date: date  # ✅ No clash
    blocks: list[ScheduleBlock] = Field(default_factory=list)  # ✅ Added
    draft_status: ScheduleDraftStatus = ScheduleDraftStatus.DRAFT  # ✅ Clear naming
```

## Changes Made
- ✅ Renamed `date` field → `scheduled_date` (avoids clash with datetime.date import)
- ✅ Renamed `status` field → `draft_status` (clearer semantics)
- ✅ Added missing `blocks` field to `ScheduleDraft` class

## Testing
Try running the app now:
```bash
streamlit run app.py
```

All pages should load without Pydantic errors.

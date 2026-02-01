import sys
import os
import json

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.llm_service import LLMService
from models.schemas import ChunkData, TranscriptLine

def test_llm_timeline_extraction():
    print("🚀 Initializing LLM Service...")
    service = LLMService()
    
    # Sample text designed to test TIMELINE extraction
    # Contains: Event Date, Action Deadline, Milestone
    sample_lines = [
        TranscriptLine(timestamp="00:00", speaker="Alice", text="Okay team, let's finalize the Q1 Roadmap."),
        TranscriptLine(timestamp="00:05", speaker="Bob", text="Sure. The product launch is set for March 15th, correct?"),
        TranscriptLine(timestamp="00:10", speaker="Alice", text="Yes, March 15th is the Go-Live date. Mark that."),
        TranscriptLine(timestamp="00:15", speaker="Alice", text="Before that, we need the marketing assets ready."),
        TranscriptLine(timestamp="00:20", speaker="Charlie", text="I'm working on them. I will submit the drafts by next Monday, February 20th."),
        TranscriptLine(timestamp="00:25", speaker="Alice", text="Great. Also, remember the investor review meeting is happening on February 28th."),
        TranscriptLine(timestamp="00:30", speaker="Bob", text="Got it. I'll prepare the slides for the 28th.")
    ]
    
    chunk = ChunkData(
        chunk_id=1,
        start_time="00:00",
        end_time="00:30",
        lines=sample_lines,
        speakers=["Alice", "Bob", "Charlie"]
    )
    
    print("\n📝 Analyzing Sample Chunk (Targeting Dates: March 15, Feb 20, Feb 28)...")
    try:
        result = service.analyze_chunk(chunk)
        
        print("\n" + "="*50)
        print("✅ ANALYSIS RESULT")
        print("="*50)
        
        print(f"\n📍 TIMELINE EVENTS ({len(result.timeline_events)} found):")
        if not result.timeline_events:
            print("   ❌ NO TIMELINE EVENTS EXTRACTED")
        for event in result.timeline_events:
            print(f"   📅 {event.when}: {event.event} (Type: {event.type})")
            
        print(f"\n⚡ ACTION ITEMS ({len(result.action_items)} found):")
        for action in result.action_items:
            deadline = getattr(action, 'deadline', 'None')
            print(f"   ☑️  {action.task} | Assigned: {action.assigned_to} | Due: {deadline}")

        print(f"\n💡 DECISIONS ({len(result.decisions)} found):")
        for decision in result.decisions:
            print(f"   g  {decision.decision}")

    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_llm_timeline_extraction()

"""Voice Agent - Main entry point for voice interactions with RoohuAI."""


from config.logging_config import logger


class VoiceAgent:
    """Main Voice Agent class for handling voice-based interactions with RoohuAI.
    
    This agent processes voice commands through speech-to-text conversion,
    routes them to RoohuAI's agent system for processing, and speaks responses
    back to the user. It integrates seamlessly with the existing Tool Manager
    and maintains the architectural integrity of the RoohuAI system.
    
    Attributes:
        speech_to_text: Tool for converting voice to text
        text_to_speech: Tool for converting text to voice
        is_listening: State indicating if the agent is actively listening
    """

    def __init__(self):
        self.is_listening = False
        self.logger = logger

    async def start_listening(self, duration: int = 10) -> str:
        """Start listening for voice input and return transcribed text.
        
        Args:
            duration: Duration of listening in seconds.
            
        Returns:
            Transcribed text from voice input.
            
        Raises:
            Exception: If voice recording or transcription fails.
        """
        self.is_listening = True
        try:
            self.logger.info("Starting voice recording for %d seconds", duration)

            from tools.speech_to_text import record_and_transcribe
            transcription = record_and_transcribe(duration)

            if transcription and transcription.strip():
                self.logger.info("Voice transcribed: %s", transcription)
                return transcription.strip()
            else:
                return ""

        except Exception as e:
            self.logger.error(f"Voice recording failed: {e}")
            return ""
        finally:
            self.is_listening = False

    async def process_voice_command(self) -> str:
        """Process a complete voice command cycle.
        
        Returns:
            The agent's transcribed response from processing the voice command.
        """
        self.logger.info("Processing voice command...")

        # Step 1: Listen and transcribe voice to text
        user_text = await self.start_listening()

        if not user_text:
            return "I'm sorry, I couldn't hear or transcribe your voice command. Please try again."

        self.logger.info(f"Processed voice command: {user_text}")

        # Step 2: Process the command through RoohuAI
        try:
            import asyncio

            from agents.manager import run as agent_run

            # Use asyncio to properly handle the async execution
            agent_response = await asyncio.get_event_loop().run_in_executor(
                None, agent_run, user_text
            )

            self.logger.info(f"Agent response: {agent_response}")

            # Step 3: Speak the response back
            await self.speak_response(agent_response)

            return agent_response

        except Exception as e:
            error_msg = f"I apologize, I encountered an error processing your request: {e}"
            self.logger.error(f"Error processing voice command: {e}")
            await self.speak_response(error_msg)
            return error_msg

    async def speak_response(self, text: str) -> None:
        """Convert text to speech and output it.
        
        Args:
            text: The text to be spoken.
        """
        self.logger.info(f"Preparing to speak: {text}")

        try:
            from datetime import datetime
            import os

            # Save audio to a temporary file
            from tools.text_to_speech import save_audio

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(
                "outputs", f"voice_response_{timestamp}.mp3"
            )

            save_audio(text, output_path)
            self.logger.info(f"Response saved to: {output_path}")

            # Note: In a real implementation, this would play the audio
            # For now, we just log the speech generation
            self.logger.info(f"Speaking response: {text[:100]}...")

        except Exception as e:
            self.logger.error(f"Failed to speak response: {e}")

    def execute_command(self, user_input: str) -> str:
        """Legacy synchronous interface for backward compatibility.
        
        Args:
            user_input: User input (text or voice command).
            
        Returns:
            Agent response.
        """
        self.logger.info(f"Executing voice command: {user_input}")

        # Check if this looks like a voice command that should trigger speech recognition
        if "voice" in user_input.lower() or "speak" in user_input.lower():
            if "start listening" in user_input.lower():
                return "Voice mode activated. Speak your command..."
            elif "stop listening" in user_input.lower():
                self.is_listening = False
                return "Voice listening stopped."

        # For other commands, process normally
        return "This is the Voice Agent. Please use natural language commands."


# Global voice agent instance
voice_agent = VoiceAgent()

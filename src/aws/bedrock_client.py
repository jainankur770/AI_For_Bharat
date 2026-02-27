"""
AWS Bedrock client wrapper with retry logic and error handling
"""
import json
import time
import boto3
from typing import List, Dict, Any, Optional
from botocore.exceptions import ClientError
import logging

from src.models.data_models import BedrockConfig
from src.utils.logging_utils import get_lambda_logger, log_bedrock_call


class BedrockClient:
    """Wrapper for AWS Bedrock API with retry logic"""
    
    def __init__(self, config: Optional[BedrockConfig] = None):
        """
        Initialize Bedrock client
        
        Args:
            config: Bedrock configuration (uses defaults if None)
        """
        self.config = config or BedrockConfig()
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=self.config.region
        )
        self.logger = get_lambda_logger(__name__)
    
    def invoke_claude(self, prompt: str, system_prompt: Optional[str] = None,
                     max_retries: int = 3) -> Dict[str, Any]:
        """
        Invoke Claude model with retry logic
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_retries: Maximum number of retry attempts
            
        Returns:
            Parsed response from Claude
            
        Raises:
            Exception: If all retries fail
        """
        messages = [
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "messages": messages
        }
        
        if system_prompt:
            request_body["system"] = system_prompt
        
        for attempt in range(max_retries):
            try:
                start_time = time.time()
                
                response = self.client.invoke_model(
                    modelId=self.config.claude_model_id,
                    body=json.dumps(request_body)
                )
                
                duration_ms = (time.time() - start_time) * 1000
                
                # Parse response
                response_body = json.loads(response['body'].read())
                
                # Extract token usage
                input_tokens = response_body.get('usage', {}).get('input_tokens', 0)
                output_tokens = response_body.get('usage', {}).get('output_tokens', 0)
                
                # Log metrics
                log_bedrock_call(
                    self.logger,
                    self.config.claude_model_id,
                    input_tokens,
                    output_tokens,
                    duration_ms
                )
                
                return response_body
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                
                # Handle throttling with exponential backoff
                if error_code == 'ThrottlingException':
                    if attempt < max_retries - 1:
                        wait_time = (2 ** attempt) * 1  # 1, 2, 4 seconds
                        self.logger.warning(
                            f"Throttled by Bedrock API. Retrying in {wait_time}s... "
                            f"(Attempt {attempt + 1}/{max_retries})"
                        )
                        time.sleep(wait_time)
                        continue
                    else:
                        self.logger.error(f"Max retries exceeded for throttling")
                        raise
                
                # Handle quota exceeded
                elif error_code == 'ServiceQuotaExceededException':
                    self.logger.error("Bedrock service quota exceeded")
                    raise
                
                # Handle other errors
                else:
                    self.logger.error(f"Bedrock API error: {error_code} - {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
                    else:
                        raise
            
            except Exception as e:
                self.logger.error(f"Unexpected error invoking Claude: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                else:
                    raise
        
        raise Exception(f"Failed to invoke Claude after {max_retries} attempts")
    
    def generate_embeddings(self, texts: List[str], max_retries: int = 3) -> List[List[float]]:
        """
        Generate embeddings using Titan Embeddings
        
        Args:
            texts: List of text strings to embed
            max_retries: Maximum number of retry attempts
            
        Returns:
            List of embedding vectors (1536 dimensions each)
            
        Raises:
            Exception: If all retries fail
        """
        embeddings = []
        
        # Process in batches of 25 (Titan limit)
        batch_size = 25
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            for attempt in range(max_retries):
                try:
                    batch_embeddings = []
                    
                    for text in batch:
                        start_time = time.time()
                        
                        request_body = {
                            "inputText": text
                        }
                        
                        response = self.client.invoke_model(
                            modelId=self.config.titan_embeddings_model_id,
                            body=json.dumps(request_body)
                        )
                        
                        duration_ms = (time.time() - start_time) * 1000
                        
                        # Parse response
                        response_body = json.loads(response['body'].read())
                        embedding = response_body.get('embedding', [])
                        
                        if not embedding:
                            raise ValueError("Empty embedding returned")
                        
                        batch_embeddings.append(embedding)
                        
                        # Log metrics (approximate token count)
                        input_tokens = len(text.split()) * 1.3  # Rough estimate
                        log_bedrock_call(
                            self.logger,
                            self.config.titan_embeddings_model_id,
                            int(input_tokens),
                            0,
                            duration_ms
                        )
                    
                    embeddings.extend(batch_embeddings)
                    break  # Success, exit retry loop
                    
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    
                    if error_code == 'ThrottlingException':
                        if attempt < max_retries - 1:
                            wait_time = (2 ** attempt) * 1
                            self.logger.warning(
                                f"Throttled by Bedrock API. Retrying in {wait_time}s..."
                            )
                            time.sleep(wait_time)
                            continue
                        else:
                            raise
                    else:
                        self.logger.error(f"Bedrock API error: {error_code}")
                        raise
                
                except Exception as e:
                    self.logger.error(f"Error generating embeddings: {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(1)
                        continue
                    else:
                        raise
        
        return embeddings
    
    def parse_claude_json_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse JSON from Claude's response
        
        Args:
            response: Raw response from Claude
            
        Returns:
            Parsed JSON object
            
        Raises:
            ValueError: If response cannot be parsed
        """
        try:
            # Extract text content
            content = response.get('content', [])
            if not content:
                raise ValueError("Empty content in Claude response")
            
            text = content[0].get('text', '')
            if not text:
                raise ValueError("Empty text in Claude response")
            
            # Try to find JSON in the response
            # Claude sometimes wraps JSON in markdown code blocks
            if '```json' in text:
                # Extract JSON from code block
                start = text.find('```json') + 7
                end = text.find('```', start)
                json_str = text[start:end].strip()
            elif '```' in text:
                # Extract from generic code block
                start = text.find('```') + 3
                end = text.find('```', start)
                json_str = text[start:end].strip()
            else:
                # Assume entire text is JSON
                json_str = text.strip()
            
            # Parse JSON
            parsed = json.loads(json_str)
            return parsed
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON from Claude response: {str(e)}")
            self.logger.error(f"Response text: {text[:500]}")
            raise ValueError(f"Invalid JSON in Claude response: {str(e)}")
        
        except Exception as e:
            self.logger.error(f"Error parsing Claude response: {str(e)}")
            raise

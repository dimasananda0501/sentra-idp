"""
Base Engine Module
==================

Abstract base class for all AI engines in Sentra-IDP.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from PIL import Image
import time


class BaseEngine(ABC):
    """
    Abstract base class for AI processing engines.
    
    All engines must implement the process() method and support
    both mock mode (for testing) and production mode (with real models).
    """
    
    def __init__(self, mock_mode: bool = True, **kwargs):
        """
        Initialize the engine.
        
        Args:
            mock_mode: If True, use mock data instead of real models
            **kwargs: Additional configuration parameters
        """
        self.mock_mode = mock_mode
        self.config = kwargs
        self._model = None
        self._processor = None
        
        # Load model if not in mock mode
        if not mock_mode:
            print(f"Initializing {self.__class__.__name__} in PRODUCTION mode...")
            self._load_model()
        else:
            print(f"Initializing {self.__class__.__name__} in MOCK mode...")
    
    @abstractmethod
    def _load_model(self) -> None:
        """
        Load the actual AI model.
        
        This method should be implemented by subclasses to load
        their specific models from Hugging Face or other sources.
        
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement _load_model()")
    
    @abstractmethod
    def _process_real(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Process image using the real AI model.
        
        Args:
            image: Input PIL Image
            **kwargs: Additional processing parameters
            
        Returns:
            Dictionary with processing results
            
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement _process_real()")
    
    @abstractmethod
    def _process_mock(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Generate mock results for testing.
        
        Args:
            image: Input PIL Image (may be used to generate realistic mock data)
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with mock results
            
        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement _process_mock()")
    
    def process(self, image: Image.Image, **kwargs) -> Dict[str, Any]:
        """
        Process an image and return results.
        
        This is the main entry point for all engines. It automatically
        routes to either mock or real processing based on the mode.
        
        Args:
            image: Input PIL Image
            **kwargs: Additional processing parameters
            
        Returns:
            Dictionary with processing results including timing information
        """
        start_time = time.time()
        
        # Validate input
        if not isinstance(image, Image.Image):
            raise ValueError(f"Expected PIL Image, got {type(image)}")
        
        # Route to appropriate processor
        if self.mock_mode:
            results = self._process_mock(image, **kwargs)
        else:
            results = self._process_real(image, **kwargs)
        
        # Add processing metadata
        processing_time = time.time() - start_time
        results["_metadata"] = {
            "engine": self.__class__.__name__,
            "mock_mode": self.mock_mode,
            "processing_time": processing_time,
            "image_size": image.size,
        }
        
        return results
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model information
        """
        return {
            "engine_name": self.__class__.__name__,
            "mock_mode": self.mock_mode,
            "model_loaded": self._model is not None,
            "processor_loaded": self._processor is not None,
            "config": self.config,
        }
    
    def __repr__(self) -> str:
        """String representation of the engine."""
        mode = "MOCK" if self.mock_mode else "PRODUCTION"
        return f"{self.__class__.__name__}(mode={mode})"


class EnginePool:
    """
    Manages multiple engines for coordinated processing.
    
    Useful for hybrid approaches that combine multiple AI models.
    """
    
    def __init__(self):
        """Initialize empty engine pool."""
        self.engines: Dict[str, BaseEngine] = {}
    
    def add_engine(self, name: str, engine: BaseEngine) -> None:
        """
        Add an engine to the pool.
        
        Args:
            name: Identifier for the engine
            engine: BaseEngine instance
        """
        self.engines[name] = engine
        print(f"Added engine '{name}' to pool")
    
    def get_engine(self, name: str) -> Optional[BaseEngine]:
        """
        Retrieve an engine from the pool.
        
        Args:
            name: Engine identifier
            
        Returns:
            BaseEngine instance or None if not found
        """
        return self.engines.get(name)
    
    def process_with_all(
        self,
        image: Image.Image,
        **kwargs
    ) -> Dict[str, Dict[str, Any]]:
        """
        Process image with all engines in the pool.
        
        Args:
            image: Input PIL Image
            **kwargs: Additional processing parameters
            
        Returns:
            Dictionary mapping engine names to their results
        """
        results = {}
        
        for name, engine in self.engines.items():
            print(f"Processing with {name}...")
            results[name] = engine.process(image, **kwargs)
        
        return results
    
    def __len__(self) -> int:
        """Return number of engines in pool."""
        return len(self.engines)
    
    def __repr__(self) -> str:
        """String representation of the engine pool."""
        return f"EnginePool(engines={list(self.engines.keys())})"

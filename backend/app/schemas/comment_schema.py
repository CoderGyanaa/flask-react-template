"""
Marshmallow schemas for comment validation and serialization.

Provides request/response validation for comment-related API endpoints.
"""
from marshmallow import Schema, fields, validate, validates, ValidationError


class CommentCreateSchema(Schema):
    """Schema for creating a new comment."""
    
    content = fields.Str(
        required=True,
        validate=[
            validate.Length(min=1, max=5000, error="Content must be between 1 and 5000 characters"),
            validate.Regexp(r'.*\S.*', error="Content cannot be only whitespace")
        ],
        error_messages={
            'required': 'Comment content is required',
            'null': 'Comment content cannot be null',
            'invalid': 'Comment content must be a string'
        }
    )
    
    @validates('content')
    def validate_content(self, value):
        """Additional validation for content field."""
        if not value or not value.strip():
            raise ValidationError('Content cannot be empty or only whitespace')


class CommentUpdateSchema(Schema):
    """Schema for updating an existing comment."""
    
    content = fields.Str(
        required=True,
        validate=[
            validate.Length(min=1, max=5000, error="Content must be between 1 and 5000 characters"),
            validate.Regexp(r'.*\S.*', error="Content cannot be only whitespace")
        ],
        error_messages={
            'required': 'Comment content is required',
            'null': 'Comment content cannot be null',
            'invalid': 'Comment content must be a string'
        }
    )
    
    @validates('content')
    def validate_content(self, value):
        """Additional validation for content field."""
        if not value or not value.strip():
            raise ValidationError('Content cannot be empty or only whitespace')


class CommentResponseSchema(Schema):
    """Schema for comment response serialization."""
    
    id = fields.Int(dump_only=True)
    content = fields.Str()
    task_id = fields.Int()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CommentListResponseSchema(Schema):
    """Schema for list of comments response."""
    
    comments = fields.List(fields.Nested(CommentResponseSchema))
    total = fields.Int()


# Schema instances for reuse
comment_create_schema = CommentCreateSchema()
comment_update_schema = CommentUpdateSchema()
comment_response_schema = CommentResponseSchema()
comment_list_response_schema = CommentListResponseSchema()